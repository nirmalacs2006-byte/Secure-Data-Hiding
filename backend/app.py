"""
app.py
Flask backend for the AES + BPCS Steganography project.

Routes
------
GET  /                  -> serves the frontend (index.html)
POST /api/embed         -> multipart form: image file, message, password
                            -> returns a PNG file (stego image) for download
POST /api/extract       -> multipart form: image file, password
                            -> returns JSON: { message: "..." }
POST /api/capacity      -> multipart form: image file
                            -> returns JSON: { capacity_bytes, image_w, image_h }

Pipeline
--------
Embed:   message --AES-256-GCM--> encrypted blob --BPCS--> stego PNG
Extract: stego PNG --BPCS--> encrypted blob --AES-256-GCM--> message

Run with:
    python3 app.py
Then open http://localhost:5000 in a browser.
"""

import io
import os
import traceback

import cv2
import numpy as np
from flask import Flask, request, jsonify, send_file, send_from_directory

import bpcs_stego as bp
from crypto_utils import encrypt_message, decrypt_message

# ----------------------------------------------------------------------
# App setup
# ----------------------------------------------------------------------

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend_new")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024  # 32 MB upload limit
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp"}


# NOTE: the CARRIER (input) image can be jpg/png/bmp -- it just needs to be
# readable by OpenCV. But the OUTPUT stego image is ALWAYS saved as PNG,
# because BPCS embeds in exact pixel values and JPEG's lossy compression
# would destroy the hidden data on the very next save.


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _read_image_from_request(file_storage) -> np.ndarray:
    """Decode an uploaded file (Werkzeug FileStorage) into a BGR uint8
    NumPy array via OpenCV, entirely in memory (no disk write needed)."""
    file_bytes = np.frombuffer(file_storage.read(), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(
            "Could not decode the uploaded file as an image. "
            "Make sure it's a valid PNG/JPG/BMP file."
        )
    return img


def _error_response(message: str, status: int = 400):
    return jsonify({"error": message}), status


# ----------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------
@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/capacity", methods=["POST"])
def api_capacity():
    """Given an uploaded carrier image, report how many bytes of secret
    payload it can hold. Lets the frontend warn the user before they type
    a message that's too long for their chosen image."""
    if "image" not in request.files:
        return _error_response("No image file uploaded under field name 'image'.")

    file = request.files["image"]
    if file.filename == "":
        return _error_response("No file selected.")
    if not _allowed_file(file.filename):
        return _error_response("Unsupported file type. Use PNG, JPG, or BMP.")

    try:
        img = _read_image_from_request(file)
        cap_bits = bp.capacity_bits(img)
        # Reserve some headroom for the AES overhead (salt+nonce+tag = 40 bytes)
        # and the BPCS internal header (12 bytes), so the number we show the
        # user is the actual usable message length in bytes.
        overhead_bytes = 16 + 12 + 16 + 12  # salt(16)+nonce(12)+gcm_tag(16)+bpcs_header(12)
        usable_bytes = max(0, (cap_bits // 8) - overhead_bytes)
        return jsonify({
            "capacity_bits": cap_bits,
            "capacity_bytes": cap_bits // 8,
            "usable_message_bytes": usable_bytes,
            "image_width": int(img.shape[1]),
            "image_height": int(img.shape[0]),
        })
    except Exception as e:
        return _error_response(str(e), 500)


@app.route("/api/embed", methods=["POST"])
def api_embed():
    """
    Form fields expected:
        image    (file)   - carrier image (PNG/JPG/BMP)
        message  (text)   - secret message to hide
        password (text)   - password used to AES-encrypt the message
    Returns: the stego PNG file as a download.
    """
    if "image" not in request.files:
        return _error_response("No image file uploaded under field name 'image'.")

    file = request.files["image"]
    message = request.form.get("message", "")
    password = request.form.get("password", "")

    if file.filename == "":
        return _error_response("No file selected.")
    if not _allowed_file(file.filename):
        return _error_response("Unsupported file type. Use PNG, JPG, or BMP.")
    if not message:
        return _error_response("Secret message must not be empty.")
    if not password:
        return _error_response("Password must not be empty.")

    try:
        carrier = _read_image_from_request(file)

        # Step 1: AES-256-GCM encrypt the message with the password
        encrypted_blob = encrypt_message(message, password)

        # Step 2: BPCS-embed the encrypted blob into the carrier image
        stego_img = bp.embed(carrier, encrypted_blob)

        # Step 3: Encode as PNG in memory (lossless -- required for BPCS)
        success, encoded = cv2.imencode(".png", stego_img)
        if not success:
            raise RuntimeError("Failed to encode stego image as PNG.")

        buffer = io.BytesIO(encoded.tobytes())
        buffer.seek(0)

        original_name = os.path.splitext(file.filename)[0]
        download_name = f"{original_name}_stego.png"

        return send_file(
            buffer,
            mimetype="image/png",
            as_attachment=True,
            download_name=download_name,
        )

    except ValueError as e:
        # Expected errors: payload too large, bad image, etc. -- 400, clear message
        return _error_response(str(e), 400)
    except Exception as e:
        traceback.print_exc()
        return _error_response(f"Unexpected server error: {e}", 500)


@app.route("/api/extract", methods=["POST"])
def api_extract():
    """
    Form fields expected:
        image    (file) - stego image (must be the lossless PNG produced by /api/embed)
        password (text) - password used to decrypt the recovered message
    Returns: JSON { message: "..." }
    """
    if "image" not in request.files:
        return _error_response("No image file uploaded under field name 'image'.")

    file = request.files["image"]
    password = request.form.get("password", "")

    if file.filename == "":
        return _error_response("No file selected.")
    if not _allowed_file(file.filename):
        return _error_response("Unsupported file type. Use the PNG stego file you downloaded.")
    if not password:
        return _error_response("Password must not be empty.")

    try:
        stego_img = _read_image_from_request(file)

        # Step 1: BPCS-extract the encrypted blob
        encrypted_blob = bp.extract(stego_img)

        # Step 2: AES-256-GCM decrypt with the provided password
        message = decrypt_message(encrypted_blob, password)

        return jsonify({"message": message})

    except ValueError as e:
        # Covers: no BPCS payload found, wrong password / tampered data, etc.
        return _error_response(str(e), 400)
    except Exception as e:
        traceback.print_exc()
        return _error_response(f"Unexpected server error: {e}", 500)


@app.errorhandler(413)
def too_large(e):
    return _error_response("File too large. Maximum upload size is 32 MB.", 413)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
