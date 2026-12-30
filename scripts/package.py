"""Build a deterministic Windows x64 ZIP using only the Go and Python standard libraries."""
from pathlib import Path
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
EXE = "SPlan8ToDXF.exe"
PACKAGE = "SPlan8ToDXF_Win64.zip"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def windows_text(path):
    return (ROOT / path).read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8")


def main():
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
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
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
        files = {
            check.name: check.read_bytes(),
            viewer.name: viewer.read_bytes(),
            EXE: data,
            "START_HERE.txt": b"\xef\xbb\xbf" + windows_text("docs/START_HERE.txt"),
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
        archive.replace(OUT / PACKAGE)
        binary.replace(OUT / EXE)
        viewer.replace(OUT / viewer.name)
        check.replace(OUT / check.name)
        (OUT / "SHA256SUMS.txt").write_bytes(digest.encode("ascii"))
        print(f"v{version}\n{digest}{sha256(data)}  {EXE}")


if __name__ == "__main__":
    main()
