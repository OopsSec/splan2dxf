"""Build a Windows x64 ZIP. Local Authenticode signing is opt-in."""
import argparse
from pathlib import Path
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
EXE = "SPlan8ToDXF.exe"
PACKAGE = "SPlan8ToDXF_Win64.zip"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def windows_text(path):
    return (ROOT / path).read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8")


def options(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--signtool", type=Path, help="Absolute path to SignTool.exe from the Windows SDK")
    parser.add_argument("--sign-thumbprint", help="Code Signing certificate thumbprint in CurrentUser/My")
    parser.add_argument("--timestamp-url", help="RFC 3161 endpoint recommended by the certificate issuer")
    args = parser.parse_args(argv)
    if not argv:
        return None
    if not (args.signtool and args.sign_thumbprint and args.timestamp_url):
        parser.error("Signing requires --signtool, --sign-thumbprint and --timestamp-url together")
    if not re.fullmatch(r"[0-9a-fA-F]{40}", args.sign_thumbprint):
        parser.error("Expected 40 hexadecimal digits for the certificate thumbprint")
    try:
        url = urlsplit(args.timestamp_url)
        valid = (url.scheme in ("http", "https") and url.hostname and url.username is None
                 and not url.fragment and url.port != 0 and not any(c.isspace() for c in args.timestamp_url))
    except ValueError:
        valid = False
    if not valid:
        parser.error("Supply an HTTP(S) timestamp URL without credentials or a fragment")
    if sys.platform != "win32":
        parser.error("Local signing requires Windows")
    if not (args.signtool.is_absolute() and args.signtool.name.lower() == "signtool.exe"
            and args.signtool.is_file()):
        parser.error("Supply the full path to the Windows SDK SignTool.exe")
    return args


def sign_windows(binary, args):
    # /sha1 identifies a store entry. Both digests use SHA-256.
    subprocess.run([str(args.signtool), "sign", "/sha1", args.sign_thumbprint, "/fd", "SHA256",
                    "/tr", args.timestamp_url, "/td", "SHA256", str(binary)], check=True)
    # /tw treats a missing timestamp as a warning. Reject warnings as well as errors.
    subprocess.run([str(args.signtool), "verify", "/pa", "/all", "/tw", "/v", str(binary)], check=True)


def main():
    signing = options(sys.argv[1:])
    out = OUT / "signed" if signing else OUT
    version = (ROOT / "VERSION").read_text(encoding="ascii").strip()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise SystemExit("Invalid VERSION")
    for path, pattern in [
        ("internal/converter/main.go", f'const version = "{version}"'),
        ("res/app.rc", f'VALUE "FileVersion", "{version}\\0"'),
        ("res/app.manifest", f'assemblyIdentity version="{version}.0"'),
    ]:
        if pattern not in (ROOT / path).read_text(encoding="utf-8"):
            raise SystemExit(f"Update version in {path}")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as folder:
        binary = Path(folder) / EXE
        env = dict(os.environ, GOOS="windows", GOARCH="amd64", CGO_ENABLED="0",
                   GOAMD64="v1", GOFLAGS="")
        subprocess.run(["go", "build", "-buildvcs=false", "-trimpath",
                        "-ldflags=-H=windowsgui -s -w", "-o", str(binary), "."],
                       cwd=ROOT, env=env, check=True)
        data = binary.read_bytes()
        if data[:2] != b"MZ" or version.encode("utf-16-le") not in data:
            raise SystemExit("Missing or stale Win64 resources. Rebuild app_windows_amd64.syso")
        viewer = Path(folder) / "SPlanViewer.html"
        subprocess.run([sys.executable, "site/build.py", "--offline", str(viewer)], cwd=ROOT, check=True)
        if not viewer.read_bytes().startswith(b"<!doctype html>"):
            raise SystemExit("Invalid offline viewer")
        check = Path(folder) / "DXFCheck.html"
        subprocess.run([sys.executable, "site/offline_check.py", str(check)], cwd=ROOT, check=True)
        if not check.read_bytes().lower().startswith(b"<!doctype html>"):
            raise SystemExit("Invalid offline DXF checker")
        guide = windows_text("docs/START_HERE.txt")
        if signing:
            sign_windows(binary, signing)
            signed = binary.read_bytes()
            if signed == data:
                raise SystemExit("SignTool did not change the executable")
            data = signed
            guide = guide.replace(b"The executable is unsigned.", b"Check the publisher in Digital Signatures.")
            guide = guide.replace("EXE не подписан.".encode(), "Проверьте издателя в цифровых подписях EXE.".encode())
        files = {
            check.name: check.read_bytes(),
            viewer.name: viewer.read_bytes(),
            EXE: data,
            "START_HERE.txt": b"\xef\xbb\xbf" + guide,
            "LICENSE.txt": windows_text("LICENSE"),
            "NOTICES.txt": windows_text("docs/NOTICES.txt"),
            "SHA256.txt": f"{sha256(data)}  {EXE}\r\n".encode("ascii"),
        }
        archive = Path(folder) / PACKAGE
        with zipfile.ZipFile(archive, "w") as z:
            for name, content in files.items():
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.create_system = 0
                info.external_attr = 32
                z.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        with zipfile.ZipFile(archive) as z:
            if set(z.namelist()) != set(files) or any(z.read(k) != v for k, v in files.items()):
                raise SystemExit("ZIP verification failed")
        digest = f"{sha256(archive.read_bytes())}  {PACKAGE}\n"
        archive.replace(out / PACKAGE)
        binary.replace(out / EXE)
        viewer.replace(out / viewer.name)
        check.replace(out / check.name)
        (out / "SHA256SUMS.txt").write_bytes(digest.encode("ascii"))
        print(f"v{version}\n{digest}{sha256(data)}  {EXE}")


if __name__ == "__main__":
    main()
