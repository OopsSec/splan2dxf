"""Exercise the packaging boundary without a real private key or Windows SDK."""
from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import package


class Packaging(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "dist"
        self.tool = Path(tmp.name) / "Windows SDK" / "signtool.exe"
        self.tool.parent.mkdir()
        self.tool.touch()
        self.args = ["--signtool", str(self.tool), "--sign-thumbprint", "A1" * 20,
                     "--timestamp-url", "https://timestamp.example.org/tsa"]
        self.version = (package.ROOT / "VERSION").read_text().strip()
        self.original = b"MZ" + self.version.encode("utf-16-le")

    def test_invalid_options(self):
        self.assertIsNone(package.options([]))
        for args in (self.args[:2], self.args[:4], self.args[2:], self.args[:-1] + ["file:///tmp"],
                     self.args[:-1] + ["https://name:pass@example.org"], self.args[:-1] + [""],
                     self.args[:3] + ["bad"] + self.args[4:], ["--signtool", "a.exe"] + self.args[2:]):
            with patch.object(sys, "platform", "win32"), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                package.options(args)
        with patch.object(sys, "platform", "linux"), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            package.options(self.args)

    def build(self, signed, failure=None):
        calls = []

        def run(cmd, **kw):
            self.assertTrue(kw["check"])
            if cmd[0] == "go":
                Path(cmd[cmd.index("-o") + 1]).write_bytes(self.original)
            elif cmd[0] == sys.executable:
                Path(cmd[-1]).write_bytes(b"<!doctype html>")
            else:
                self.assertEqual(cmd[0], str(self.tool))
                self.assertEqual(Path(cmd[-1]).name, package.EXE)
                calls.append(cmd[1:-1])
                if cmd[1] == failure:
                    raise subprocess.CalledProcessError(2, cmd)
                if cmd[1] == "sign" and failure != "unchanged":
                    Path(cmd[-1]).write_bytes(self.original + b"test marker")

        with patch.object(package, "OUT", self.out), patch.object(sys, "platform", "win32"), \
                patch.object(sys, "argv", ["package.py"] + (self.args if signed else [])), \
                patch.object(subprocess, "run", side_effect=run), redirect_stdout(io.StringIO()):
            package.main()
        return calls

    def test_separate_packages(self):
        self.assertEqual(self.build(False), [])
        self.assertEqual(self.build(True), [
            ["sign", "/sha1", self.args[3], "/fd", "SHA256", "/tr", self.args[5], "/td", "SHA256"],
            ["verify", "/pa", "/all", "/tw", "/v"],
        ])
        for path, binary in [(self.out, self.original), (self.out / "signed", self.original + b"test marker")]:
            archive = path / package.PACKAGE
            self.assertEqual((path / "SHA256SUMS.txt").read_text().split()[0], package.sha256(archive.read_bytes()))
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(z.read(package.EXE), binary)
                self.assertEqual(z.read("SHA256.txt").decode().split()[0], package.sha256(binary))
                guide = z.read("START_HERE.txt").decode("utf-8-sig")
                for notice in ("The executable is unsigned.", "EXE не подписан."):
                    self.assertEqual(notice in guide, path == self.out)

    def test_failed_signature_never_packaged(self):
        for failure in ("sign", "verify", "unchanged"):
            with self.assertRaises(SystemExit if failure == "unchanged" else subprocess.CalledProcessError):
                self.build(True, failure)
            self.assertFalse(list(self.out.rglob("*.zip")))


if __name__ == "__main__":
    unittest.main()
