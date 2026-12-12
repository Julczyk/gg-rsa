import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def run_cli(self, *args, cwd):
        env = os.environ.copy()
        env["PYTHONPATH"] = str(PROJECT_ROOT) + os.pathsep + env.get("PYTHONPATH", "")
        return subprocess.run(
            [sys.executable, "-m", "gg_rsa", *args],
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            timeout=30,
        )

    def generate_keys(self, cwd):
        result = self.run_cli(
            "keygen", "--bits", "128", "--public", "pub.json", "--private", "priv.json", cwd=cwd
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(os.name == "posix", "POSIX file permissions required")
    def test_private_key_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            self.generate_keys(cwd)
            self.assertEqual(stat.S_IMODE((cwd / "priv.json").stat().st_mode), 0o600)

    def test_keygen_refuses_to_overwrite_either_key(self):
        for existing, other in (("pub.json", "priv.json"), ("priv.json", "pub.json")):
            with self.subTest(existing=existing), tempfile.TemporaryDirectory() as directory:
                cwd = Path(directory)
                (cwd / existing).write_bytes(b"original")
                result = self.run_cli(
                    "keygen", "--bits", "128", "--public", "pub.json",
                    "--private", "priv.json", cwd=cwd,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual((cwd / existing).read_bytes(), b"original")
                self.assertFalse((cwd / other).exists())

    def test_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            self.generate_keys(cwd)
            for content in ('{"blocks":', '[[1, true]]'):
                with self.subTest(content=content):
                    (cwd / "bad.json").write_text(content, encoding="utf-8")
                    result = self.run_cli(
                        "decrypt", "--private", "priv.json", "--in", "bad.json",
                        "--out", "wynik", cwd=cwd,
                    )
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn("bad.json", result.stderr)
                    self.assertFalse((cwd / "wynik").exists())

    def test_cli_keygen_encrypt_decrypt_sign_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            self.generate_keys(cwd)
            self.assertTrue((cwd / "pub.json").is_file())
            self.assertTrue((cwd / "priv.json").is_file())

            result = self.run_cli(
                "encrypt", "--public", "pub.json", "--text", "Cześć", "--out", "c.json", cwd=cwd
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((cwd / "c.json").is_file())

            result = self.run_cli(
                "decrypt", "--private", "priv.json", "--in", "c.json", "--out", "wynik", cwd=cwd
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((cwd / "wynik").read_bytes(), "Cześć".encode("utf-8"))

            result = self.run_cli(
                "sign", "--private", "priv.json", "--text", "Cześć", "--out", "sig.json", cwd=cwd
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((cwd / "sig.json").is_file())

            result = self.run_cli(
                "verify", "--public", "pub.json", "--text", "Cześć",
                "--signature", "sig.json", cwd=cwd,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            result = self.run_cli(
                "verify", "--public", "pub.json", "--text", "Cześć!",
                "--signature", "sig.json", cwd=cwd,
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_cli_accepts_file_input_and_demo(self):
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            source = cwd / "source.bin"
            source.write_bytes(b"\x00" + "Cześć".encode("utf-8") + b"\xff")
            self.generate_keys(cwd)
            result = self.run_cli(
                "encrypt", "--public", "pub.json", "--in", "source.bin", "--out", "c.json", cwd=cwd
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            result = self.run_cli(
                "decrypt", "--private", "priv.json", "--in", "c.json", "--out", "recovered.bin", cwd=cwd
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((cwd / "recovered.bin").read_bytes(), source.read_bytes())

            result = self.run_cli("demo", cwd=cwd)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
