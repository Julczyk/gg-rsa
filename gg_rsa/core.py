"""Key construction and arithmetic for the GG-RSA group of units."""

import secrets
from dataclasses import dataclass
from math import gcd, lcm

GaussianInteger = tuple[int, int]

_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
# Forišek and Jančina, theorem 3 (Sinclair's bases for n < 2**64).
_DETERMINISTIC_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_PRIMALITY_ROUNDS = 64


@dataclass(frozen=True)
class PublicKey:
    n: int
    u: int
    v: int


@dataclass(frozen=True)
class PrivateKey:
    n: int
    s: int
    t: int


def _is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    for prime in _SMALL_PRIMES:
        if n % prime == 0:
            return n == prime

    odd_part = n - 1
    squarings = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        squarings += 1

    if n < 2**64:
        bases = (base % n for base in _DETERMINISTIC_BASES)
    else:
        bases = (secrets.randbelow(n - 3) + 2 for _ in range(_PRIMALITY_ROUNDS))

    for base in bases:
        if base == 0:
            continue
        residue = pow(base, odd_part, n)
        if residue in (1, n - 1):
            continue
        for _ in range(squarings - 1):
            residue = residue * residue % n
            if residue == n - 1:
                break
        else:
            return False
    return True


def _generate_prime(bits: int, residue: int) -> int:
    leading_bit = 1 << (bits - 1)
    while True:
        candidate = leading_bit | (secrets.randbits(bits - 3) << 2) | residue
        if _is_prime(candidate):
            return candidate


def _make_keys(n: int, group_exponent: int, u: int, v: int) -> tuple[PublicKey, PrivateKey]:
    inverse = pow((u - v) * (u + v), -1, group_exponent)
    return PublicKey(n, u, v), PrivateKey(
        n, inverse * u % group_exponent, -inverse * v % group_exponent
    )


def derive_keys(p: int, q: int, u: int, v: int) -> tuple[PublicKey, PrivateKey]:
    """Derive a key pair from the factors and positive public exponents."""
    if not _is_integer(p) or p <= 0 or p % 4 != 3:
        raise ValueError("p must be a prime congruent to 3 modulo 4")
    if not _is_integer(q) or q <= 0 or q % 4 != 1:
        raise ValueError("q must be a prime congruent to 1 modulo 4")
    if not _is_integer(u) or not _is_integer(v) or min(u, v) < 1:
        raise ValueError("public exponents must be positive integers")
    if not _is_prime(p) or not _is_prime(q):
        raise ValueError("p and q must be prime")

    group_exponent = lcm(p * p - 1, q - 1)
    if gcd((u - v) * (u + v), group_exponent) != 1:
        raise ValueError("u² - v² must be coprime to the group exponent")
    return _make_keys(p * q, group_exponent, u, v)


def generate_keys(bits: int = 2048) -> tuple[PublicKey, PrivateKey]:
    """Generate a key pair whose modulus has exactly the requested bit length."""
    if not _is_integer(bits) or bits < 64:
        raise ValueError("modulus bit length must be an integer of at least 64")

    while True:
        p = _generate_prime(bits // 2, 3)
        q = _generate_prime(bits - bits // 2, 1)
        n = p * q
        if n.bit_length() == bits:
            break

    group_exponent = lcm(p * p - 1, q - 1)
    while True:
        u = secrets.randbelow(group_exponent - 1) + 1
        v = secrets.randbelow(group_exponent - 1) + 1
        if gcd((u - v) * (u + v), group_exponent) == 1:
            return _make_keys(n, group_exponent, u, v)


def _multiply(left: GaussianInteger, right: GaussianInteger, n: int) -> GaussianInteger:
    a, b = left
    c, d = right
    return (a * c - b * d) % n, (a * d + b * c) % n


def _power(base: GaussianInteger, exponent: int, n: int) -> GaussianInteger:
    result = (1, 0)
    while exponent:
        if exponent & 1:
            result = _multiply(result, base, n)
        exponent >>= 1
        if exponent:
            base = _multiply(base, base, n)
    return result


def _apply(
    value: GaussianInteger, n: int, first: int, second: int, minimum: int
) -> GaussianInteger:
    if not _is_integer(n) or n < 15 or n % 4 != 3:
        raise ValueError("invalid GG-RSA modulus")
    if not _is_integer(first) or not _is_integer(second) or min(first, second) < minimum:
        raise ValueError("invalid key exponents")
    # The group exponent is even, so an invertible determinant is odd.
    if (first - second) % 2 == 0:
        raise ValueError("key exponents must have opposite parity")
    if (
        not isinstance(value, tuple)
        or len(value) != 2
        or not all(_is_integer(component) for component in value)
    ):
        raise ValueError("expected a pair of integer Gaussian coordinates")

    a, b = value
    a %= n
    b %= n
    if gcd(a * a + b * b, n) != 1:
        raise ValueError("Gaussian integer must be a unit modulo n")

    direct = _power((a, b), first, n)
    conjugated = _power((a, -b % n), second, n)
    return _multiply(direct, conjugated, n)


def encrypt(m: GaussianInteger, public_key: PublicKey) -> GaussianInteger:
    """Encrypt a Gaussian unit and return its reduced coordinates."""
    if not isinstance(public_key, PublicKey):
        raise ValueError("expected a PublicKey")
    return _apply(m, public_key.n, public_key.u, public_key.v, minimum=1)


def decrypt(c: GaussianInteger, private_key: PrivateKey) -> GaussianInteger:
    """Decrypt a Gaussian unit and return its reduced coordinates."""
    if not isinstance(private_key, PrivateKey):
        raise ValueError("expected a PrivateKey")
    return _apply(c, private_key.n, private_key.s, private_key.t, minimum=0)
