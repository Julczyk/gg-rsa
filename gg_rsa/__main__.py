"""Polski interfejs uruchamiany przez python3 -m gg_rsa."""

import argparse
import json
import os
from pathlib import Path
import sys

from .core import PrivateKey, PublicKey, decrypt, derive_keys, encrypt, generate_keys
from .messages import decrypt_bytes, encrypt_bytes, sign, verify


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m gg_rsa",
        description="Dydaktyczne szyfrowanie i podpisywanie GG-RSA.",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="komenda")

    keygen = commands.add_parser("keygen", help="wygeneruj parę kluczy")
    keygen.add_argument(
        "--bits", type=int, default=2048, help="liczba bitów modułu (minimum 64, domyślnie 2048)"
    )
    keygen.add_argument("--public", type=Path, required=True, help="plik klucza publicznego")
    keygen.add_argument("--private", type=Path, required=True, help="plik klucza prywatnego")

    for name, help_text, key in (
        ("encrypt", "zaszyfruj wiadomość", "public"),
        ("decrypt", "odszyfruj wiadomość", "private"),
        ("sign", "podpisz wiadomość", "private"),
        ("verify", "sprawdź podpis wiadomości", "public"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument(f"--{key}", type=Path, required=True, help="plik klucza JSON")
        if name in ("encrypt", "decrypt"):
            command.add_argument("--mode", choices=("raw", "oaep"), default="raw",
                                 help="tryb GG-RSA (domyślnie raw)")
        if name == "decrypt":
            command.add_argument("--in", dest="input_path", type=Path, required=True,
                                 help="plik szyfrogramu JSON")
            command.add_argument("--out", type=Path, help="plik wyniku (domyślnie stdout)")
        else:
            source = command.add_mutually_exclusive_group(required=True)
            source.add_argument("--text", help="wiadomość tekstowa kodowana jako UTF-8")
            source.add_argument("--in", dest="input_path", type=Path, help="plik wiadomości")
            if name == "verify":
                command.add_argument("--signature", type=Path, required=True, help="plik podpisu JSON")
            else:
                command.add_argument("--out", type=Path, required=True, help="plik wyniku JSON")

    commands.add_parser("demo", help="pokaż szyfrowanie i deszyfrowanie dla p=3, q=5")
    return parser


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"{path}: nie można odczytać JSON ({exc})") from exc


def _read_key(path: Path, key_type: type[PublicKey] | type[PrivateKey]):
    key = _read_json(path)
    fields = ("n", "u", "v") if key_type is PublicKey else ("n", "s", "t")
    if not isinstance(key, dict) or set(key) != set(fields):
        raise ValueError(f"{path}: oczekiwano klucza z polami {', '.join(fields)}")
    n, first, second = values = tuple(key[field] for field in fields)
    if any(type(value) is not int for value in values):
        raise ValueError(f"{path}: pola klucza muszą być liczbami całkowitymi")
    minimum = 1 if key_type is PublicKey else 0
    if n <= 1 or min(first, second) < minimum:
        raise ValueError(f"{path}: wartości klucza poza dozwolonym zakresem")
    return key_type(n, first, second)


def _pair(value, label: str) -> tuple[int, int]:
    if not isinstance(value, list) or len(value) != 2 or any(type(x) is not int for x in value):
        raise ValueError(f"{label}: oczekiwano pary liczb całkowitych")
    return value[0], value[1]


def _json_bytes(value) -> bytes:
    return (json.dumps(value) + "\n").encode("utf-8")


def _write_new(path: Path, data: bytes, *, private: bool = False) -> None:
    mode = 0o600 if private else 0o666
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        with os.fdopen(fd, "wb") as stream:
            if private and os.name == "posix":
                os.fchmod(stream.fileno(), mode)
            stream.write(data)
    except BaseException:
        path.unlink()
        raise


def _keygen(args: argparse.Namespace) -> None:
    if args.bits < 64:
        raise ValueError("--bits musi wynosić co najmniej 64")
    get_digit_limit = getattr(sys, "get_int_max_str_digits", None)
    digit_limit = get_digit_limit() if get_digit_limit is not None else 0
    if digit_limit:
        # L < p²q, so exponents need at most bits + bits // 2 bits.
        # 30103 / 100000 is an upper bound on log10(2).
        exponent_bits = digit_limit * 100000 // 30103
        max_bits = (2 * exponent_bits + 1) // 3
        if args.bits > max_bits:
            raise ValueError(
                f"--bits może wynosić najwyżej {max_bits} przy limicie Pythona "
                f"wynoszącym {digit_limit} cyfr dziesiętnych dla liczb w JSON"
            )
    public, private = generate_keys(bits=args.bits)
    public_json = _json_bytes({"n": public.n, "u": public.u, "v": public.v})
    private_json = _json_bytes({"n": private.n, "s": private.s, "t": private.t})
    _write_new(args.private, private_json, private=True)
    try:
        _write_new(args.public, public_json)
    except BaseException:
        args.private.unlink()
        raise


def _demo() -> None:
    public, private = derive_keys(3, 5, 2, 1)
    message = (2, 2)
    ciphertext = encrypt(message, public)
    recovered = decrypt(ciphertext, private)
    print("p=3, q=5")
    print(f"Klucz publiczny (n, u, v): {(public.n, public.u, public.v)}")
    print(f"Klucz prywatny (n, s, t): {(private.n, private.s, private.t)}")
    print(f"Wiadomość: {message}")
    print(f"Szyfrogram: {ciphertext}")
    print(f"Po odszyfrowaniu: {recovered}")


def _run(args: argparse.Namespace) -> int:
    if args.command == "keygen":
        _keygen(args)
    elif args.command == "demo":
        _demo()
    elif args.command == "decrypt":
        private = _read_key(args.private, PrivateKey)
        value = _read_json(args.input_path)
        if not isinstance(value, list):
            raise ValueError(f"{args.input_path}: oczekiwano listy bloków szyfrogramu")
        blocks = [_pair(block, f"{args.input_path}, blok {index}")
                  for index, block in enumerate(value, start=1)]
        data = decrypt_bytes(blocks, private, mode=args.mode)
        if args.out is None:
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
        else:
            _write_new(args.out, data)
    else:
        data = args.input_path.read_bytes() if args.input_path is not None else args.text.encode("utf-8")
        if args.command == "encrypt":
            public = _read_key(args.public, PublicKey)
            _write_new(args.out, _json_bytes(encrypt_bytes(data, public, mode=args.mode)))
        elif args.command == "sign":
            private = _read_key(args.private, PrivateKey)
            _write_new(args.out, _json_bytes(sign(data, private)))
        else:
            public = _read_key(args.public, PublicKey)
            signature = _pair(_read_json(args.signature), str(args.signature))
            if not verify(data, signature, public):
                print("Podpis nieprawidłowy.")
                return 1
            print("Podpis prawidłowy.")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return _run(args)
    except FileExistsError as exc:
        print(f"Błąd: plik już istnieje: {exc.filename}", file=sys.stderr)
    except FileNotFoundError as exc:
        print(f"Błąd: ścieżka nie istnieje: {exc.filename}", file=sys.stderr)
    except PermissionError as exc:
        print(f"Błąd: brak dostępu: {exc.filename}", file=sys.stderr)
    except (OSError, ValueError) as exc:
        print(f"Błąd: {exc}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
