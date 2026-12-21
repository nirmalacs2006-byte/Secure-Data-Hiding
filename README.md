
# StegoVault Data – AES-Encrypted BPCS Image Steganography
Hide a password-encrypted text message inside an ordinary image. The
message is invisible to the eye and unreadable without the password, even
if someone suspects the image is carrying data.

```
message --[AES-256-GCM encrypt]--> ciphertext --[BPCS embed]--> stego PNG
stego PNG --[BPCS extract]--> ciphertext --[AES-256-GCM decrypt]--> message
```

## Why this combination

- **AES-256-GCM** (via the `cryptography` library) provides *authenticated*
  encryption — if the password is wrong or the data was tampered with,
  decryption fails loudly instead of returning silent garbage.
- **BPCS (Bit-Plane Complexity Segmentation)** is a steganography technique
  that hides data in the *noisy* regions of an image's bit-planes — areas
  the human eye already reads as visual noise — rather than uniformly
  flipping least-significant bits everywhere (as basic LSB steganography
  does). This means BPCS can typically hide far more data with less visible
  distortion than LSB, because it only touches blocks that are already
  "busy" enough to absorb the change.
- Encrypting **before** embedding means that even if someone correctly
  guesses an image contains BPCS data and extracts the raw bytes, they get
  ciphertext, not the message.

## Project structure

```
stego_project/
├── backend/
│   ├── app.py              Flask app — HTTP routes
│   ├── bpcs_stego.py       BPCS steganography engine (NumPy)
│   ├── crypto_utils.py     AES-256-GCM encrypt/decrypt (cryptography lib)
│   ├── requirements.txt
│   └── tests/
│       └── test_pipeline.py   17 automated tests covering every layer
└── frontend/
    └── index.html          Upload UI (drag-drop image, message, password)
```

## Running it

```bash
cd backend
pip install -r requirements.txt
python3 app.py
```

Then open **http://localhost:5000** in a browser. Flask serves the frontend
directly, so there's nothing else to start.

### Running the tests

```bash
cd backend
python3 tests/test_pipeline.py
# or, if you have pytest installed:
python3 -m pytest tests/ -v
```

## How to use it

**Hide a message**
1. Open the "Hide a message" tab.
2. Drop in a carrier image (PNG/JPG/BMP). The app immediately checks and
   shows how many bytes of message that image can hold.
3. Type your secret message and a password.
4. Click **Hide message in image** — a stego PNG downloads. This is the
   file you share. It looks like a normal image.

**Reveal a message**
1. Open the "Reveal a message" tab.
2. Upload the stego PNG (must be the exact file produced by the hide step
   — re-saving/recompressing it elsewhere can destroy the hidden data).
3. Enter the same password.
4. Click **Reveal hidden message**.

## How BPCS works, in a bit more detail

1. Each color channel of the image is split into 8 **bit-planes** (one per
   bit position, MSB to LSB).
2. Bit-planes are converted to **Gray code** first. This is a standard BPCS
   step: in plain binary, a smooth gradient in pixel values (e.g.
   127→128) can flip *every* bit-plane at once (01111111 → 10000000),
   creating false "noise" in the bit-planes that doesn't reflect the image
   at all. Gray code guarantees adjacent pixel values differ by only 1
   bit, so bit-planes stay visually coherent with the actual image.
3. Each bit-plane is divided into small blocks (8×8 by default).
4. Each block's **complexity** is measured by counting black/white pixel
   transitions along its rows and columns, normalized to a 0–1 scale (a
   checkerboard pattern scores 1.0; a flat block scores 0.0).
5. Blocks scoring at or above a threshold (**alpha**, default 0.3 — meaning
   "30% as complex as a checkerboard or more") are considered visual noise
   already, so they're replaced with our secret data instead.
6. A block's first bit is reserved as a **conjugation flag**. If the
   secret data placed into a block would itself look "too smooth" (below
   the threshold, so it wouldn't be found again on extraction), the block
   is XORed with a checkerboard pattern first, which mathematically
   guarantees its complexity becomes `1 - original complexity` — pushing
   it back above the threshold — and the flag bit records that this
   happened so extraction can reverse it.
7. The first several blocks store a small header (`BPCS` magic bytes + the
   payload's bit-length), so extraction knows exactly how many bits to
   read back out, and can immediately tell whether an image contains
   BPCS data at all.

**Important constraint:** BPCS embeds in *exact* pixel values, so the
output must always be saved losslessly. The backend always returns a PNG
regardless of what format the carrier image was uploaded as — uploading a
JPEG as the carrier is fine (it gets decoded to raw pixels first), but the
*output* stego file must never be re-compressed as JPEG afterward, or the
hidden data will be destroyed.

## Security notes

- Passwords are never stored — they only exist transiently in memory
  during a single request, used to derive an AES key via PBKDF2-HMAC-SHA256
  (200,000 iterations) with a random salt stored alongside the ciphertext.
- The Flask dev server (`app.run(debug=True)`) is for local development
  only. For real deployment, run behind a production WSGI server (e.g.
  `gunicorn app:app`) with `debug=False`, and serve over HTTPS.
- Steganography hides the *existence* of a secret; it is not a substitute
  for strong encryption on its own. Combining both (as this project does)
  means an observer who suspects an image is carrying data still can't
  read it without the password.
- This is an educational/personal-use implementation. It hasn't undergone
  professional security review or formal steganalysis testing, so don't
  rely on it for high-stakes secrecy.

## Extending to video

The project is structured so video support can be added without
restructuring: `bpcs_stego.embed()`/`extract()` already operate on a single
NumPy frame (`H × W × channels`), so a video pipeline would mainly need to:
1. Read frames with `cv2.VideoCapture`,
2. choose a subset of frames to carry the payload (spreading bits across
   several frames, or using one frame per message chunk),
3. write frames back with a **lossless** codec (e.g. FFV1 in an `.mkv`
   container, or a PNG image sequence) — like images, BPCS-in-video cannot
   survive lossy compression (H.264/H.265 would destroy the hidden bits).

# Secure-Data-Hiding
A secure data hiding system using AES encryption and BPCS steganography to protect confidential information and files within digital images.
