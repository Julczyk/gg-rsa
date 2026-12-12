import math
import unittest
from dataclasses import is_dataclass

from gg_rsa.core import PrivateKey, PublicKey, decrypt, derive_keys, encrypt


class CoreTests(unittest.TestCase):
    def test_gaussian_integer_example(self):
        public, private = derive_keys(3, 5, 2, 1)
        self.assertEqual(public, PublicKey(15, 2, 1))
        self.assertEqual(private, PrivateKey(15, 6, 5))
        self.assertTrue(is_dataclass(public))
        self.assertTrue(is_dataclass(private))
        self.assertEqual(encrypt((2, 2), public), (1, 1))
        self.assertEqual(decrypt((1, 1), private), (2, 2))

    def test_exhaustion_of_units_modulo_15(self):
        units = [
            (a, b)
            for a in range(15)
            for b in range(15)
            if math.gcd(a * a + b * b, 15) == 1
        ]
        self.assertEqual(len(units), 128)
        public, private = derive_keys(3, 5, 2, 1)
        for message in units:
            with self.subTest(message=message):
                self.assertEqual(decrypt(encrypt(message, public), private), message)

    def test_second_prime_pair(self):
        public, private = derive_keys(7, 13, 3, 2)
        message = (2, 1)
        self.assertEqual(decrypt(encrypt(message, public), private), message)

    def test_rejects_non_units_and_invalid_parameters(self):
        public, private = derive_keys(3, 5, 2, 1)
        for message in ((0, 0), (3, 0), (0, 5)):
            with self.subTest(message=message), self.assertRaises(ValueError):
                encrypt(message, public)
        for ciphertext in ((0, 0), (3, 0)):
            with self.subTest(ciphertext=ciphertext), self.assertRaises(ValueError):
                decrypt(ciphertext, private)
        for args in ((3, 3, 2, 1), (3, 5, 1, 1), (3, 5, 2, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                derive_keys(*args)
        with self.assertRaises(ValueError):
            encrypt((1,), public)


if __name__ == "__main__":
    unittest.main()
