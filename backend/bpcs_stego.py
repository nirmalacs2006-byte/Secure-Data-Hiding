"""
bpcs_stego.py
BPCS (Bit-Plane Complexity Segmentation) Steganography engine.

Implements the algorithm described by Eiji Kawaguchi & Richard O. Eason
(1998): images are decomposed into Gray-coded bit-planes, each bit-plane is
divided into small blocks, and blocks whose "complexity" (noise-likeness)
exceeds a threshold are considered safe to overwrite with secret data,
because the human eye cannot distinguish noise from more noise.

This implementation works directly on NumPy arrays (as loaded by
cv2.imread), so it's independent of any particular image codec. The
*output* must be saved losslessly (PNG/BMP) -- BPCS embeds in exact pixel
values, so JPEG-style lossy compression would destroy the hidden data.

Conjugation: a secret data block might itself happen to look "smooth"
(low complexity), which would make it unrecoverable (the extractor only
collects blocks above the complexity threshold). BPCS solves this by
reserving each block's top-left bit as a "conjugation flag": if the
remaining (block_size*block_size - 1) data bits, placed into the block,
would be too smooth, we XOR them with a checkerboard pattern (which
provably pushes complexity to (1 - complexity), so for alpha < 0.5 this
always clears the threshold) and set the flag bit to 1. The extractor
reads the flag first and un-conjugates if needed.

Public API
----------
    capacity_bits(carrier_bgr, block_size=8, alpha=0.3) -> int
    embed(carrier_bgr, payload_bytes, block_size=8, alpha=0.3) -> np.ndarray
    extract(stego_bgr, block_size=8, alpha=0.3) -> bytes
"""

import numpy as np

DEFAULT_BLOCK_SIZE = 8
DEFAULT_ALPHA = 0.3

_HEADER_MAGIC = b"BPCS"
_HEADER_LEN_BYTES = 8  # stores payload length in BITS, big-endian


# ----------------------------------------------------------------------
# Bit-plane <-> Gray code conversion
# ----------------------------------------------------------------------
def _binary_to_gray(plane_stack):
    """(8,H,W) PBC bit-planes (MSB first) -> (8,H,W) Gray-code bit-planes."""
    gray = np.empty_like(plane_stack)
    gray[0] = plane_stack[0]
    for i in range(1, 8):
        gray[i] = np.bitwise_xor(plane_stack[i - 1], plane_stack[i])
    return gray


def _gray_to_binary(gray_stack):
    """Inverse of _binary_to_gray."""
    binary = np.empty_like(gray_stack)
    binary[0] = gray_stack[0]
    for i in range(1, 8):
        binary[i] = np.bitwise_xor(binary[i - 1], gray_stack[i])
    return binary


def _channel_to_bitplanes(channel):
    """uint8 2D array (H,W) -> (8,H,W) PBC bit-planes (MSB first)."""
    h, w = channel.shape
    planes = np.empty((8, h, w), dtype=np.uint8)
    for i in range(8):
        planes[i] = (channel >> (7 - i)) & 1
    return planes


def _bitplanes_to_channel(planes):
    """(8,H,W) PBC bit-planes (MSB first) -> uint8 2D array (H,W)."""
    h, w = planes.shape[1], planes.shape[2]
    channel = np.zeros((h, w), dtype=np.uint8)
    for i in range(8):
        channel |= (planes[i] << (7 - i))
    return channel


# ----------------------------------------------------------------------
# Complexity measurement
# ----------------------------------------------------------------------
def _block_complexity(block):
    """Border-transition complexity, normalized to [0, 1]."""
    bh, bw = block.shape
    horiz = np.count_nonzero(block[:, :-1] != block[:, 1:])
    vert = np.count_nonzero(block[:-1, :] != block[1:, :])
    max_transitions = 2 * bh * bw - bh - bw
    return (horiz + vert) / max_transitions if max_transitions > 0 else 0.0


def _checkerboard(shape):
    bh, bw = shape
    yy, xx = np.indices((bh, bw))
    return ((yy + xx) % 2).astype(np.uint8)


# ----------------------------------------------------------------------
# Block iteration
# ----------------------------------------------------------------------
def _iter_blocks(plane_shape, block_size):
    h, w = plane_shape
    for y in range(0, h - h % block_size, block_size):
        for x in range(0, w - w % block_size, block_size):
            yield y, x


# ----------------------------------------------------------------------
# Payload <-> block helpers (1 flag bit + (N-1) data bits per block)
# ----------------------------------------------------------------------
def _bytes_to_payload_blocks(data: bytes, block_size: int):
    """
    Split payload bytes into blocks of (block_size*block_size - 1) data
    bits each. Position [0,0] of every returned block is a placeholder
    (always 0 here) for the conjugation flag, set later during embedding.
    """
    capacity_per_block = block_size * block_size - 1
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))
    n_blocks = int(np.ceil(len(bits) / capacity_per_block)) if len(bits) else 1
    padded = np.zeros(n_blocks * capacity_per_block, dtype=np.uint8)
    padded[:len(bits)] = bits

    blocks = np.zeros((n_blocks, block_size, block_size), dtype=np.uint8)
    for i in range(n_blocks):
        flat = np.zeros(block_size * block_size, dtype=np.uint8)
        flat[1:] = padded[i * capacity_per_block:(i + 1) * capacity_per_block]
        blocks[i] = flat.reshape(block_size, block_size)
    return blocks


def _payload_blocks_to_bytes(blocks: np.ndarray, n_bits: int):
    """Inverse of _bytes_to_payload_blocks. Each block contributes
    (block_size*block_size - 1) data bits (position [0,0] excluded; caller
    must have already un-conjugated each block). Result truncated to n_bits."""
    n_blocks, bh, bw = blocks.shape
    capacity_per_block = bh * bw - 1
    out_bits = np.empty(n_blocks * capacity_per_block, dtype=np.uint8)
    for i in range(n_blocks):
        flat = blocks[i].reshape(-1)
        out_bits[i * capacity_per_block:(i + 1) * capacity_per_block] = flat[1:]
    flat_bits = out_bits[:n_bits]
    pad = (-len(flat_bits)) % 8
    if pad:
        flat_bits = np.concatenate([flat_bits, np.zeros(pad, dtype=np.uint8)])
    return np.packbits(flat_bits).tobytes()


def _build_header(payload_bit_length: int) -> bytes:
    return _HEADER_MAGIC + payload_bit_length.to_bytes(_HEADER_LEN_BYTES, "big")


def _parse_header(header_bytes: bytes) -> int:
    if header_bytes[:4] != _HEADER_MAGIC:
        raise ValueError(
            "No BPCS payload found (bad magic header). Wrong image, or "
            "block_size/alpha don't match what was used to embed."
        )
    return int.from_bytes(header_bytes[4:4 + _HEADER_LEN_BYTES], "big")


# ----------------------------------------------------------------------
# Public API
# ----------------------------------------------------------------------
def capacity_bits(carrier_bgr: np.ndarray, block_size: int = DEFAULT_BLOCK_SIZE,
                   alpha: float = DEFAULT_ALPHA) -> int:
    """
    Number of usable PAYLOAD bits (excludes the 1 flag bit per block) the
    carrier can hold at this threshold, across channels and bit-planes
    1..7 (plane 0, the most visually significant, is never touched).
    """
    channels = carrier_bgr.shape[2]
    data_bits_per_block = block_size * block_size - 1
    total_complex_blocks = 0

    for c in range(channels):
        pbc_planes = _channel_to_bitplanes(carrier_bgr[:, :, c])
        gray_planes = _binary_to_gray(pbc_planes)
        for plane_idx in range(1, 8):
            plane = gray_planes[plane_idx]
            for y, x in _iter_blocks(plane.shape, block_size):
                block = plane[y:y + block_size, x:x + block_size]
                if _block_complexity(block) >= alpha:
                    total_complex_blocks += 1

    return total_complex_blocks * data_bits_per_block


def embed(carrier_bgr: np.ndarray, payload_bytes: bytes,
          block_size: int = DEFAULT_BLOCK_SIZE, alpha: float = DEFAULT_ALPHA) -> np.ndarray:
    """Embed payload_bytes into carrier_bgr using BPCS. Returns a new uint8
    image array, same shape as carrier_bgr."""
    if carrier_bgr.dtype != np.uint8:
        raise ValueError("Carrier image must be uint8 (8-bit per channel).")
    if carrier_bgr.ndim != 3:
        raise ValueError("Carrier image must have shape (H, W, channels).")

    header = _build_header(len(payload_bytes) * 8)
    full_payload = header + payload_bytes
    data_blocks = _bytes_to_payload_blocks(full_payload, block_size)
    n_blocks_needed = data_blocks.shape[0]

    cap = capacity_bits(carrier_bgr, block_size, alpha)
    needed_bits = n_blocks_needed * (block_size * block_size - 1)
    if needed_bits > cap:
        raise ValueError(
            f"Payload too large for this carrier image at alpha={alpha}: "
            f"need {needed_bits} payload bits, carrier capacity is {cap} bits. "
            f"Use a larger image, a smaller message, or lower alpha."
        )

    checkerboard = _checkerboard((block_size, block_size))
    out = carrier_bgr.copy()
    channels = out.shape[2]
    block_idx = 0

    for c in range(channels):
        if block_idx >= n_blocks_needed:
            break
        pbc_planes = _channel_to_bitplanes(out[:, :, c])
        gray_planes = _binary_to_gray(pbc_planes)

        for plane_idx in range(1, 8):
            if block_idx >= n_blocks_needed:
                break
            plane = gray_planes[plane_idx]

            for y, x in _iter_blocks(plane.shape, block_size):
                if block_idx >= n_blocks_needed:
                    break
                region = plane[y:y + block_size, x:x + block_size]
                if _block_complexity(region) >= alpha:
                    secret_block = data_blocks[block_idx].copy()
                    secret_block[0, 0] = 0  # flag=0 candidate
                    if _block_complexity(secret_block) < alpha:
                        conjugated = np.bitwise_xor(secret_block, checkerboard)
                        conjugated[0, 0] = 1  # flag=1: conjugated
                        plane[y:y + block_size, x:x + block_size] = conjugated
                    else:
                        plane[y:y + block_size, x:x + block_size] = secret_block
                    block_idx += 1

            gray_planes[plane_idx] = plane

        pbc_planes = _gray_to_binary(gray_planes)
        out[:, :, c] = _bitplanes_to_channel(pbc_planes)

    return out


def extract(stego_bgr: np.ndarray, block_size: int = DEFAULT_BLOCK_SIZE,
            alpha: float = DEFAULT_ALPHA) -> bytes:
    """Recover the payload embedded in stego_bgr by embed()."""
    if stego_bgr.dtype != np.uint8 or stego_bgr.ndim != 3:
        raise ValueError("Stego image must be a uint8 array of shape (H, W, channels).")

    channels = stego_bgr.shape[2]
    data_bits_per_block = block_size * block_size - 1
    header_bits_needed = (4 + _HEADER_LEN_BYTES) * 8
    header_blocks_needed = int(np.ceil(header_bits_needed / data_bits_per_block))

    checkerboard = _checkerboard((block_size, block_size))
    collected_blocks = []  # already un-conjugated
    payload_bit_length = None
    total_blocks_needed = header_blocks_needed

    for c in range(channels):
        if len(collected_blocks) >= total_blocks_needed:
            break
        pbc_planes = _channel_to_bitplanes(stego_bgr[:, :, c])
        gray_planes = _binary_to_gray(pbc_planes)

        for plane_idx in range(1, 8):
            if len(collected_blocks) >= total_blocks_needed:
                break
            plane = gray_planes[plane_idx]

            for y, x in _iter_blocks(plane.shape, block_size):
                if len(collected_blocks) >= total_blocks_needed:
                    break
                region = plane[y:y + block_size, x:x + block_size]
                if _block_complexity(region) >= alpha:
                    flag = region[0, 0]
                    recovered = np.bitwise_xor(region, checkerboard) if flag == 1 else region.copy()
                    collected_blocks.append(recovered)

                    if payload_bit_length is None and len(collected_blocks) == header_blocks_needed:
                        stacked = np.stack(collected_blocks)
                        header_bytes = _payload_blocks_to_bytes(stacked, header_bits_needed)
                        payload_bit_length = _parse_header(header_bytes)
                        total_bits = header_bits_needed + payload_bit_length
                        total_blocks_needed = int(np.ceil(total_bits / data_bits_per_block))

    if payload_bit_length is None:
        raise ValueError(
            "Could not recover BPCS payload: image may not contain hidden "
            "data, or block_size/alpha don't match the embedding parameters."
        )

    stacked = np.stack(collected_blocks)
    total_bits = header_bits_needed + payload_bit_length
    all_bytes = _payload_blocks_to_bytes(stacked, total_bits)
    return all_bytes[4 + _HEADER_LEN_BYTES:]
