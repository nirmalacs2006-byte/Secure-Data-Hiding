"""
test_pipeline.py
Automated tests for the AES + BPCS steganography project.

Run with:
    cd backend
    python3 -m pytest tests/ -v

Or without pytest installed:
    python3 tests/test_pipeline.py
"""

import os
import sys
import io

import numpy as np
import cv2

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bpcs_stego as bp
from crypto_utils import encrypt_message, decrypt_message
from app import app


def make_test_carrier(h=256, w=256, seed=0):
    """Build a reasonably photo-like (not pure random) test image."""
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    for c in range(3):
        base = (np.sin(xx / 25.0 + c) * 50 + 128 + np.cos(yy / 18.0) * 30).astype(np.int32)
        noise = rng.integers(-18, 18, (h, w))
        img[:, :, c] = np.clip(base + noise, 0, 255).astype(np.uint8)
    return img


# ----------------------------------------------------------------------
# BPCS core tests
# ----------------------------------------------------------------------
def test_bpcs_round_trip_basic():
    carrier = make_test_carrier(seed=1)
    payload = b"Hello, BPCS world!"
    stego = bp.embed(carrier, payload)
    recovered = bp.extract(stego)
    assert recovered == payload


def test_bpcs_round_trip_empty_payload():
    carrier = make_test_carrier(seed=2)
    stego = bp.embed(carrier, b"")
    recovered = bp.extract(stego)
    assert recovered == b""


def test_bpcs_round_trip_large_payload():
    carrier = make_test_carrier(h=400, w=400, seed=3)
    payload = os.urandom(2000)  # simulate an AES blob of decent size
    cap = bp.capacity_bits(carrier)
    assert len(payload) * 8 < cap, "test carrier too small for this payload size"
    stego = bp.embed(carrier, payload)
    recovered = bp.extract(stego)
    assert recovered == payload


def test_bpcs_oversized_payload_raises():
    carrier = make_test_carrier(h=16, w=16, seed=4)
    try:
        bp.embed(carrier, b"X" * 100000)
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_bpcs_extract_with_no_payload_raises():
    carrier = make_test_carrier(seed=5)
    try:
        bp.extract(carrier)
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_bpcs_survives_png_file_round_trip(tmp_path=None):
    carrier = make_test_carrier(seed=6)
    payload = b"survives disk round trip"
    stego = bp.embed(carrier, payload)

    path = "/tmp/_bpcs_test_stego.png"
    cv2.imwrite(path, stego)
    reloaded = cv2.imread(path)
    os.remove(path)

    recovered = bp.extract(reloaded)
    assert recovered == payload


# ----------------------------------------------------------------------
# AES crypto tests
# ----------------------------------------------------------------------
def test_aes_round_trip():
    msg = "The quick brown fox jumps over the lazy dog."
    pw = "test-password-123"
    blob = encrypt_message(msg, pw)
    assert decrypt_message(blob, pw) == msg


def test_aes_wrong_password_raises():
    blob = encrypt_message("secret", "right-password")
    try:
        decrypt_message(blob, "wrong-password")
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_aes_tamper_detection():
    blob = bytearray(encrypt_message("secret", "pw"))
    blob[-1] ^= 0xFF
    try:
        decrypt_message(bytes(blob), "pw")
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_aes_unicode():
    msg = "Unicode test: caf\u00e9, \u4f60\u597d, \U0001F512"
    pw = "pw"
    blob = encrypt_message(msg, pw)
    assert decrypt_message(blob, pw) == msg


# ----------------------------------------------------------------------
# Full pipeline test (AES + BPCS together)
# ----------------------------------------------------------------------
def test_full_pipeline_aes_plus_bpcs():
    carrier = make_test_carrier(h=300, w=300, seed=7)
    message = "Combined AES+BPCS pipeline test message."
    password = "CombinedTest!2026"

    encrypted = encrypt_message(message, password)
    stego = bp.embed(carrier, encrypted)
    extracted = bp.extract(stego)
    assert extracted == encrypted
    decrypted = decrypt_message(extracted, password)
    assert decrypted == message


def test_full_pipeline_wrong_password_at_the_end():
    carrier = make_test_carrier(seed=8)
    message = "Another message"
    encrypted = encrypt_message(message, "correct-pw")
    stego = bp.embed(carrier, encrypted)
    extracted = bp.extract(stego)
    try:
        decrypt_message(extracted, "incorrect-pw")
        assert False, "expected ValueError"
    except ValueError:
        pass


# ----------------------------------------------------------------------
# Flask API tests (using Flask's test client, no real server needed)
# ----------------------------------------------------------------------
def _encode_png_bytes(img):
    success, encoded = cv2.imencode(".png", img)
    assert success
    return encoded.tobytes()


def test_api_capacity():
    client = app.test_client()
    carrier_bytes = _encode_png_bytes(make_test_carrier(seed=9))
    resp = client.post(
        "/api/capacity",
        data={"image": (io.BytesIO(carrier_bytes), "carrier.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["usable_message_bytes"] > 0


def test_api_embed_and_extract_round_trip():
    client = app.test_client()
    carrier_bytes = _encode_png_bytes(make_test_carrier(seed=10))
    message = "API round trip test"
    password = "ApiTestPw!"

    embed_resp = client.post(
        "/api/embed",
        data={
            "image": (io.BytesIO(carrier_bytes), "carrier.png"),
            "message": message,
            "password": password,
        },
        content_type="multipart/form-data",
    )
    assert embed_resp.status_code == 200
    stego_bytes = embed_resp.data

    extract_resp = client.post(
        "/api/extract",
        data={
            "image": (io.BytesIO(stego_bytes), "stego.png"),
            "password": password,
        },
        content_type="multipart/form-data",
    )
    assert extract_resp.status_code == 200
    assert extract_resp.get_json()["message"] == message


def test_api_extract_wrong_password_returns_400():
    client = app.test_client()
    carrier_bytes = _encode_png_bytes(make_test_carrier(seed=11))

    embed_resp = client.post(
        "/api/embed",
        data={
            "image": (io.BytesIO(carrier_bytes), "carrier.png"),
            "message": "secret",
            "password": "right-pw",
        },
        content_type="multipart/form-data",
    )
    stego_bytes = embed_resp.data

    extract_resp = client.post(
        "/api/extract",
        data={
            "image": (io.BytesIO(stego_bytes), "stego.png"),
            "password": "wrong-pw",
        },
        content_type="multipart/form-data",
    )
    assert extract_resp.status_code == 400
    assert "error" in extract_resp.get_json()


def test_api_embed_missing_fields_returns_400():
    client = app.test_client()
    carrier_bytes = _encode_png_bytes(make_test_carrier(h=32, w=32, seed=12))

    resp = client.post(
        "/api/embed",
        data={"image": (io.BytesIO(carrier_bytes), "x.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400


def test_api_embed_oversized_message_returns_400():
    client = app.test_client()
    carrier_bytes = _encode_png_bytes(make_test_carrier(h=16, w=16, seed=13))

    resp = client.post(
        "/api/embed",
        data={
            "image": (io.BytesIO(carrier_bytes), "x.png"),
            "message": "X" * 10000,
            "password": "pw",
        },
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400


# ----------------------------------------------------------------------
# Allow running directly without pytest
# ----------------------------------------------------------------------
if __name__ == "__main__":
    test_functions = [
        (name, obj) for name, obj in list(globals().items())
        if name.startswith("test_") and callable(obj)
    ]
    passed, failed = 0, 0
    for name, fn in test_functions:
        try:
            fn()
            print(f"PASS: {name}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {name} -> {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed out of {len(test_functions)} tests")
    sys.exit(1 if failed else 0)
