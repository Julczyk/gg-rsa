import math
import unittest

from gg_rsa.core import generate_keys
from gg_rsa.messages import decrypt_bytes, encrypt_bytes, sign, verify


class MessageTests(unittest.TestCase):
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
