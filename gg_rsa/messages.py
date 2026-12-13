"""Byte messages and signatures for the educational GG-RSA model.

A version 1 message frame contains the magic ``b'GGR\x01'``, the payload
length (8 bytes, big-endian), the payload, and its SHA-256 digest (32 bytes).
The final chunk is right-padded with zero bytes. Each chunk has
``(n.bit_length() - 1) // 8`` bytes and is interpreted as the big-endian
real coordinate. The imaginary coordinate is the first of 1, 2 that
makes the pair a unit. The core encrypts each pair in order. Even an empty
message has a frame. The digest checks consistency and is unauthenticated.

For signatures, SHAKE256 absorbs ``b'GG-RSA/signature/v1\0'``, the minimal
big-endian encoding of n, the SHA-256 digest of the payload, and a 64-bit
big-endian counter starting at zero. Its output provides two candidates of
the modulus byte width. Each is masked to the modulus bit length. The
first counter yielding an in-range unit determines the signed pair.
"""

from __future__ import annotations

from collections.abc import Iterable
from hashlib import sha256, shake_256
from math import gcd
from secrets import token_bytes

from .core import PrivateKey, PublicKey, decrypt, encrypt

_MAGIC = b"GGR\x01"
_LENGTH_BYTES = 8
_HEADER_BYTES = len(_MAGIC) + _LENGTH_BYTES
_DIGEST_BYTES = sha256().digest_size
_SIGNATURE_DOMAIN = b"GG-RSA/signature/v1\0"


def _modulus(key: PublicKey | PrivateKey) -> int:
    if not isinstance(key, (PublicKey, PrivateKey)):
        raise ValueError("Expected a GG-RSA key")
    n = key.n
    if not isinstance(n, int) or isinstance(n, bool) or n <= 1:
        raise ValueError("Invalid modulus")
    return n


def _chunk_width(n: int) -> int:
    if n.bit_length() < 64 or n % 2 == 0:
        raise ValueError("Byte encoding requires an odd modulus of at least 64 bits")
    return (n.bit_length() - 1) // 8


def _require_bytes(data: bytes) -> None:
    if not isinstance(data, bytes):
        raise ValueError("Message data must be bytes")


def _is_unit(a: int, b: int, n: int) -> bool:
    return gcd(a * a + b * b, n) == 1


def _coordinates(pair: tuple[int, int]) -> tuple[int, int]:
    if not isinstance(pair, tuple) or len(pair) != 2:
        raise ValueError("Expected a pair of integer coordinates")
    if not all(isinstance(value, int) and not isinstance(value, bool) for value in pair):
        raise ValueError("Expected a pair of integer coordinates")
    return pair


def _is_canonical_unit(a: int, b: int, n: int) -> bool:
    return 0 <= a < n and 0 <= b < n and _is_unit(a, b, n)


def _chunk_unit(real: int, n: int) -> tuple[int, int]:
    # Modulo p, nonzero imaginary coordinates 1 and 2 give nonzero norms
    # because -1 is not a square. Modulo q, their norms differ by 3, so
    # at least one is nonzero since q >= 5.
    for imaginary in (1, 2):
        if _is_unit(real, imaginary, n):
            return real, imaginary
    raise ValueError("Modulus is incompatible with byte encoding")


def _payload_width(n: int, mode: str) -> int:
    width = _chunk_width(n)
    if mode == "raw":
        return width
    if mode != "oaep":
        raise ValueError("Expected raw or oaep")
    # OAEP's leading zero is implicit in the integer representation.
    if width <= 2 * _DIGEST_BYTES + 1:
        raise ValueError("GG-RSA-OAEP requires at least 529 bits")
    return width - 2 * _DIGEST_BYTES - 1


def _mask(data: bytes, seed: bytes) -> bytes:
    """XOR with MGF1-SHA256."""
    mask = b"".join(sha256(seed + i.to_bytes(4, "big")).digest()
                    for i in range((len(data) + _DIGEST_BYTES - 1) // _DIGEST_BYTES))
    return bytes(a ^ b for a, b in zip(data, mask))


def _label_hash(index: int) -> bytes:
    return sha256(b"GG-RSA/OAEP/v1\0" + index.to_bytes(8, "big")).digest()


def _oaep_encode(chunk: bytes, index: int) -> bytes:
    # Framing always supplies a full chunk, so OAEP's zero padding is empty.
    seed = token_bytes(_DIGEST_BYTES)
    masked_db = _mask(_label_hash(index) + b"\x01" + chunk, seed)
    return _mask(seed, masked_db) + masked_db


def _oaep_decode(encoded: bytes, index: int) -> bytes:
    masked_seed, masked_db = encoded[:_DIGEST_BYTES], encoded[_DIGEST_BYTES:]
    db = _mask(masked_db, _mask(masked_seed, masked_db))
    if not db.startswith(_label_hash(index) + b"\x01"):
        raise ValueError("Invalid OAEP block")
    return db[_DIGEST_BYTES + 1:]


def encrypt_bytes(data: bytes, public_key: PublicKey, *, mode: str = "raw") -> list[tuple[int, int]]:
    """Encode a byte message and encrypt its blocks in order."""
    _require_bytes(data)
    n = _modulus(public_key)
    width = _payload_width(n, mode)
    frame = _MAGIC + len(data).to_bytes(_LENGTH_BYTES, "big") + data + sha256(data).digest()

    blocks = []
    for offset in range(0, len(frame), width):
        chunk = frame[offset : offset + width].ljust(width, b"\0")
        if mode == "oaep":
            chunk = _oaep_encode(chunk, len(blocks))
        real = int.from_bytes(chunk, "big")
        blocks.append(encrypt(_chunk_unit(real, n), public_key))
    return blocks


def decrypt_bytes(blocks: Iterable[tuple[int, int]], private_key: PrivateKey, *, mode: str = "raw") -> bytes:
    """Decrypt an iterable of blocks and validate the reconstructed frame."""
    n = _modulus(private_key)
    width = _payload_width(n, mode)
    encoded_width = _chunk_width(n)
    real_limit = 1 << (8 * encoded_width)
    try:
        block_iterator = iter(blocks)
    except TypeError as exc:
        raise ValueError("Expected an iterable of ciphertext blocks") from exc

    frame = bytearray()
    for index, block in enumerate(block_iterator):
        a, b = _coordinates(block)
        if not _is_canonical_unit(a, b, n):
            raise ValueError("Ciphertext block must be a reduced unit modulo n")
        real, imaginary = decrypt(block, private_key)
        if not 0 <= real < real_limit or (real, imaginary) != _chunk_unit(real, n):
            raise ValueError("Invalid encoded block")
        chunk = real.to_bytes(encoded_width, "big")
        frame.extend(_oaep_decode(chunk, index) if mode == "oaep" else chunk)

    if len(frame) < _HEADER_BYTES + _DIGEST_BYTES or not frame.startswith(_MAGIC):
        raise ValueError("Invalid message frame header")
    size = int.from_bytes(frame[len(_MAGIC) : _HEADER_BYTES], "big")
    payload_end = _HEADER_BYTES + size
    digest_end = payload_end + _DIGEST_BYTES
    if not digest_end <= len(frame) < digest_end + width or any(frame[digest_end:]):
        raise ValueError("Invalid message frame length or padding")
    data = bytes(frame[_HEADER_BYTES:payload_end])
    if frame[payload_end:digest_end] != sha256(data).digest():
        raise ValueError("Invalid message frame checksum")
    return data


def _signature_unit(data: bytes, n: int) -> tuple[int, int]:
    bits = n.bit_length()
    width = (bits + 7) // 8
    mask = (1 << bits) - 1
    seed = shake_256(_SIGNATURE_DOMAIN + n.to_bytes(width, "big") + sha256(data).digest())
    for counter in range(1 << 64):
        candidate = seed.copy()
        candidate.update(counter.to_bytes(8, "big"))
        raw = candidate.digest(2 * width)
        a = int.from_bytes(raw[:width], "big") & mask
        b = int.from_bytes(raw[width:], "big") & mask
        if _is_canonical_unit(a, b, n):
            return a, b
    raise ValueError("Could not map the message digest to a unit")


def sign(data: bytes, private_key: PrivateKey) -> tuple[int, int]:
    """Apply the private operation to the message's signature representative."""
    _require_bytes(data)
    return decrypt(_signature_unit(data, _modulus(private_key)), private_key)


def verify(data: bytes, signature: tuple[int, int], public_key: PublicKey) -> bool:
    """Return False for an invalid signature pair and raise ValueError for bad types."""
    _require_bytes(data)
    n = _modulus(public_key)
    a, b = _coordinates(signature)
    if not _is_canonical_unit(a, b, n):
        return False
    return encrypt(signature, public_key) == _signature_unit(data, n)
