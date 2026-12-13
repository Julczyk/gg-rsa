import math
import unittest

from gg_rsa.core import decrypt, derive_keys, generate_keys
from gg_rsa.messages import decrypt_bytes, encrypt_bytes, sign, verify


class MessageTests(unittest.TestCase):
    def test_modes(self):
        public, private = generate_keys(1024)
        for data in (b"", bytes(range(256))):
            raw = encrypt_bytes(data, public)
            self.assertEqual(raw, encrypt_bytes(data, public, mode="raw"))
            blocks = encrypt_bytes(data, public, mode="oaep")
            self.assertNotEqual(blocks, encrypt_bytes(data, public, mode="oaep"))
            self.assertEqual(data, decrypt_bytes(blocks, private, mode="oaep"))
            with self.assertRaises(ValueError):
                decrypt_bytes(raw, private, mode="oaep")
            with self.assertRaises(ValueError):
                decrypt_bytes(blocks, private)
        with self.assertRaises(ValueError):
            decrypt_bytes(reversed(blocks), private, mode="oaep")
        with self.assertRaises(ValueError):
            encrypt_bytes(b"", self.public, mode="oaep")

    @classmethod
    def setUpClass(cls):
        cls.public, cls.private = generate_keys(bits=128)

    def test_bytes_round_trip_including_zeros_unicode_and_multiple_blocks(self):
        payloads = (
            b"",
            b"\x00",
            b"\x00\x01\xff\x00",
            "Cześć — Zażółć gęślą jaźń 🌍".encode("utf-8"),
            bytes(range(256)) * 3,
        )
        for data in payloads:
            with self.subTest(length=len(data)):
                blocks = encrypt_bytes(data, self.public)
                if data:
                    self.assertGreater(len(blocks), 1 if len(data) > 1 else 0)
                self.assertEqual(decrypt_bytes(blocks, self.private), data)

    def test_encoding_falls_back_to_imaginary_two(self):
        public, private = derive_keys(2**61 - 1, 5, 9, 8)
        # The 12-byte header and two zero bytes fill two 7-byte blocks.
        data = bytes(2) + (2).to_bytes(7, "big") + bytes(7)
        blocks = encrypt_bytes(data, public)
        # For real part 2, the first candidate has norm 5, a factor of n.
        self.assertEqual(decrypt(blocks[2], private), (2, 2))
        self.assertEqual(decrypt(blocks[3], private), (0, 1))
        self.assertEqual(decrypt_bytes(blocks, private), data)

    def test_rejects_truncated_ciphertext(self):
        blocks = encrypt_bytes(bytes(range(64)), self.public)
        with self.assertRaises(ValueError):
            decrypt_bytes(blocks[:-1], self.private)

    def test_rejects_substituted_payload_block(self):
        blocks = encrypt_bytes(b"A" * 64, self.public)
        other = encrypt_bytes(b"B" * 64, self.public)
        # Block 1 contains only payload. Keep the original header and digest.
        self.assertNotEqual(blocks[1], other[1])
        blocks[1] = other[1]
        with self.assertRaises(ValueError):
            decrypt_bytes(blocks, self.private)

    def test_rejects_malformed_blocks(self):
        for blocks in ([(0, 0)], [(3, 0)], [(1,)], ["not a block"]):
            with self.subTest(blocks=blocks), self.assertRaises(ValueError):
                decrypt_bytes(blocks, self.private)
        with self.assertRaises(ValueError):
            encrypt_bytes("text", self.public)

    def test_signature_and_changed_message(self):
        data = "Cześć".encode("utf-8")
        signature = sign(data, self.private)
        self.assertIsInstance(signature, tuple)
        self.assertEqual(len(signature), 2)
        self.assertTrue(verify(data, signature, self.public))
        self.assertFalse(verify(data + b"!", signature, self.public))
        n = self.public.n
        altered_signature = next(
            (a, b)
            for a in range(n)
            for b in range(n)
            if (a, b) != signature
            and math.gcd(a * a + b * b, n) == 1
        )
        self.assertFalse(verify(data, altered_signature, self.public))

    def test_rejects_bad_signing_inputs(self):
        with self.assertRaises(ValueError):
            sign("text", self.private)
        self.assertFalse(verify(b"data", (0, 0), self.public))


if __name__ == "__main__":
    unittest.main()
