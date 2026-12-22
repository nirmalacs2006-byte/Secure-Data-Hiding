<div align="center">

# 🔐 StegoVault Data

### Secure Data Concealment Using AES-256-GCM and BPCS Image Steganography

**Encrypt. Conceal. Protect.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![AES](https://img.shields.io/badge/Encryption-AES--256--GCM-2563EB?style=for-the-badge)
![BPCS](https://img.shields.io/badge/Steganography-BPCS-0891B2?style=for-the-badge)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

A locally hosted, interactive web application that encrypts confidential text and conceals it within digital images using a hybrid approach to information security.

[Overview](#project-overview) · [Features](#key-features) · [Workflow](#how-it-works) · [Architecture](#system-architecture) · [Installation](#installation-and-execution) · [Roadmap](#future-enhancements)

</div>

---

## Project Overview

StegoVault Data combines **Advanced Encryption Standard (AES-256-GCM)** with **Bit-Plane Complexity Segmentation (BPCS)** to protect confidential text messages. The application encrypts a message using a password-derived key before embedding the encrypted payload into complex regions of a cover image.

The resulting stego image is exported as a lossless PNG. A recipient with the original stego image and the correct password can extract and decrypt the message through the web interface.

The project demonstrates the integration of cryptography, digital image processing and web development in an educational information-security application.

## Problem Statement and Solution

Conventional encryption protects message contents but does not conceal the presence of encrypted data. Basic steganography can conceal a message, but without encryption an extracted payload may be readable. Simple LSB embedding also has limitations in capacity and detectability.

StegoVault Data addresses these challenges through two complementary layers:

| Challenge | Proposed solution |
| --- | --- |
| Unauthorized reading of confidential messages | AES-256-GCM authenticated encryption |
| Visible presence of encrypted messages | Conceal ciphertext inside an image using BPCS |
| Limited embedding capacity | Select complex bit-plane blocks for embedding |
| Incorrect passwords or modified ciphertext | Authenticated decryption rejects invalid ciphertext |
| Payload larger than available image capacity | Calculate available message capacity before embedding |

These measures improve confidentiality and concealment but do not guarantee undetectability or resistance to all attacks.

## Key Features

- **Password-based encryption:** AES-256-GCM with a key derived using PBKDF2-HMAC-SHA256 and a random salt.
- **BPCS image steganography:** Embeds encrypted data in complex bit-plane blocks rather than relying only on least-significant bits.
- **Dynamic embedding capacity:** Calculates the available message capacity for the selected cover image.
- **Secure data embedding:** Combines the confidential message, password and cover image to produce a stego PNG.
- **Secure data extraction:** Recovers and decrypts the embedded message using the correct password.
- **Image upload and preview:** Browser-based interface for selecting images and viewing file information.
- **Message usage indicator:** Displays message size in bytes relative to available embedding capacity.
- **Lossless image output:** Exports stego images in PNG format to preserve embedded data.
- **Authentication checks:** Rejects incorrect passwords and invalid authenticated ciphertext.
- **Integrated web application:** Flask serves the frontend and exposes the processing APIs.

## How It Works

StegoVault Data uses two complementary security layers: **AES-256-GCM protects the contents**, while **BPCS conceals the encrypted payload inside an image**.

### 1. Embed a Confidential Message

```text
 Confidential Message + Password
               │
               ▼
      AES-256-GCM Encryption
               │
               ▼
        Encrypted Message
               │
               ▼
 Cover Image → BPCS Embedding
               │
               ▼
        Stego Image (.PNG)
```

| Step | What happens? |
| --- | --- |
| 1. Input | Select a cover image and enter a message and password. |
| 2. Encrypt | AES converts the message into unreadable encrypted data. |
| 3. Embed | BPCS hides the encrypted data inside the cover image. |
| 4. Download | Save the generated stego PNG. |

### 2. Extract a Confidential Message

```text
        Stego Image (.PNG)
               │
               ▼
         BPCS Extraction
               │
               ▼
        Encrypted Message
               │
               ▼
 Password → AES-256-GCM Decryption
               │
               ▼
     Original Confidential Message
```

| Step | What happens? |
| --- | --- |
| 1. Upload | Select the original stego PNG. |
| 2. Extract | BPCS retrieves the encrypted data. |
| 3. Decrypt | AES authenticates and decrypts the data using the password. |
| 4. Recover | Display the original message if authentication succeeds. |

> An incorrect password or invalid authenticated ciphertext results in a decryption error. Share the original PNG without editing or recompression, and communicate the password separately through a trusted channel.

### BPCS Processing Technique

1. Split each image color channel into eight bit-planes and convert the binary representation to Gray code.
2. Divide the bit-planes into 8 × 8 blocks.
3. Calculate block complexity using normalized horizontal and vertical bit transitions.
4. Select blocks meeting the complexity threshold (default alpha = 0.3).
5. Embed the encrypted payload in eligible blocks. Use checkerboard conjugation and a flag when necessary to preserve block complexity and enable recovery.
6. Store a BPCS header containing the payload length to support extraction.
7. Reconstruct the image and export it as a lossless PNG.

Gray coding helps avoid artificial bit-plane complexity caused by binary transitions between adjacent intensity values.

## System Architecture

```text
                  USER
                    ↕
        FRONTEND (Web Interface)
         HTML · CSS · JavaScript
                    ↕
            HTTP / REST API
                    ↕
           BACKEND (Flask)
              Python
                    ↕
       ┌────────────┴────────────┐
       ▼                         ▼
   AES ENGINE               BPCS ENGINE
   Encryption               Image embedding
   Decryption               Image extraction
       └────────────┬────────────┘
                    ▼
              FINAL RESULT
       Stego PNG or recovered text
```

| Layer | Responsibility |
| --- | --- |
| Presentation | Image selection, message input, password input and result display |
| Application | Flask request handling and workflow coordination |
| Cryptography | Key derivation, authenticated encryption and decryption |
| Steganography | Capacity calculation, bit-plane processing, embedding and extraction |
| Image processing | Image decoding, pixel-array manipulation and PNG encoding |

### API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Serve the web interface |
| POST | `/api/capacity` | Calculate image dimensions and available embedding capacity |
| POST | `/api/embed` | Encrypt and embed a message; return a stego PNG |
| POST | `/api/extract` | Extract and decrypt a message; return the result as JSON |

## Technologies Used

| Category | Technology | Purpose |
| --- | --- | --- |
| Programming language | Python | Backend processing |
| Web framework | Flask | HTTP APIs and frontend delivery |
| Frontend | HTML5, CSS3, JavaScript | Interactive user interface |
| Encryption | AES-256-GCM | Authenticated message encryption |
| Key derivation | PBKDF2-HMAC-SHA256 | Password-based key derivation (200,000 iterations) |
| Steganography | BPCS | Image-based data concealment |
| Cryptography library | cryptography | Encryption and key derivation primitives |
| Numerical processing | NumPy | Bit-plane and pixel-array operations |
| Image processing | OpenCV | Image decoding and encoding |
| Version control | Git and GitHub | Source-code management |

## Project Structure

```text
Secure-Data-Hiding/
├── backend/
│   ├── app.py                 # Flask application and API endpoints
│   ├── bpcs_stego.py          # BPCS steganography engine
│   ├── crypto_utils.py        # Encryption and decryption utilities
│   ├── requirements.txt       # Python dependencies
│   └── tests/
│       └── test_pipeline.py   # Automated pipeline tests
├── frontend_new/
│   ├── index.html             # Web interface
│   ├── style.css              # Interface styling
│   └── script.js              # Client-side logic and API integration
├── .gitignore
└── README.md
```

## Installation and Execution

### Prerequisites

- Python 3 and pip
- Git (for cloning the repository)
- A modern web browser

### Step 1: Clone the repository

```bash
git clone https://github.com/nirmalacs2006-byte/Secure-Data-Hiding.git
cd Secure-Data-Hiding
```

If the project is already available locally, open that folder instead of cloning it again.

### Step 2: Create a virtual environment (recommended)

```powershell
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
cd backend
python -m pip install -r requirements.txt
```

### Step 4: Start the Flask application

```bash
python app.py
```

### Step 5: Open the application

Visit **[http://localhost:5000](http://localhost:5000)** in your browser.

Flask serves the frontend directly; a separate frontend server is not required. On systems where Python is invoked as `python3`, substitute that command for `python`.

## User Guide

| Embed a confidential message | Extract a confidential message |
| --- | --- |
| 1. Open the Embed page. | 1. Open the Extract page. |
| 2. Select a cover image (PNG, JPG/JPEG or BMP). | 2. Select the original stego PNG. |
| 3. Review the available embedding capacity. | 3. Enter the original password. |
| 4. Enter the confidential message and password. | 4. Select Extract & Decrypt Message. |
| 5. Select Encrypt & Embed Message. | 5. View the recovered message. |
| 6. Save the downloaded stego PNG. | |

> **Important:** Share the original stego PNG without resizing, editing or lossy recompression. Send the password through a separate trusted channel.

## Testing

From the `backend` directory, run:

```bash
python tests/test_pipeline.py
```

Alternatively, if pytest is installed:

```bash
python -m pytest tests/ -v
```

The existing project documentation describes 17 automated tests covering the processing pipeline. Run the suite to verify the current implementation.

## Security Considerations and Limitations

- Passwords are not intentionally persisted by the application. A random salt is stored with the ciphertext for key derivation.
- AES-256-GCM provides confidentiality and authentication when used correctly. Password strength remains important because weak passwords can be guessed offline.
- BPCS provides concealment, not guaranteed invisibility to steganalysis. The project has not undergone formal steganalysis testing or an independent security audit.
- Embedded information depends on exact pixel values. Resizing, editing or lossy image recompression may destroy it.
- Available embedding capacity varies with image dimensions and complexity.
- The Flask development server and debug mode are intended for local development only. Production deployment requires debug mode disabled, a production WSGI server and HTTPS.
- This is an educational implementation, not a certified security product. Do not rely on it for high-stakes secrecy.

## Future Enhancements

The following are proposed improvements, not claims of currently implemented functionality.

| Enhancement | Objective |
| --- | --- |
| Image quality analysis | Compare cover and stego images using MSE, PSNR and SSIM |
| Bit-plane visualization | Illustrate BPCS block selection and complexity |
| Performance dashboard | Measure encryption, embedding and extraction time |
| File embedding | Extend support beyond text to selected binary file types |
| Video steganography | Extend frame-based embedding using lossless video or image sequences |
| Downloadable analysis reports | Export capacity, performance and image quality metrics |
| Security evaluation | Conduct steganalysis, malformed-input and password-resistance testing |
| Production deployment | Deploy as a publicly accessible cloud-hosted web application with hardened configuration, HTTPS and resource limits |

For future video support, the existing frame-based BPCS engine could be integrated with OpenCV video processing and lossless output such as FFV1 in an MKV container. Ordinary lossy video compression is not suitable for preserving exact embedded bits.

## Conclusion

StegoVault Data demonstrates how authenticated encryption and image steganography can work together to protect confidential text. By combining AES-256-GCM, BPCS and an interactive web interface, the project provides a practical foundation for exploring secure data concealment and digital image processing.

---

<div align="center">

**StegoVault Data** · Encrypt. Conceal. Protect.

Developed as an educational project in cryptography, steganography and web development.

</div>
