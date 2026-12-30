"""Check an splan2dxf executable against the public drawing baselines, or compare two export folders."""
import argparse
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path
import re
import subprocess
import tempfile


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
# SHA-256 after replacing just the six generated values with <metadata>.
# Review intentional writer changes with --compare before updating these.
BASELINE = {
    "demo.dxf": "59ee829d09910ee9075322ae187eb22d3855c1456a7ddee294ae8873edf151bf",
    # 1.13.2 A4 sample. Only two separators and ten frame lineweights changed.
    "indicator.dxf": "de44165af39035755b35ce51bb4cd55819dcaba2e22159f13c3550195fb645aa",
    "variants_001.dxf": "6d8e1a2f79f78374615ea2ca127ce579b5ce318263a82db4a48bbf158164f826",
    "variants_002.dxf": "b6711b882ab36870404acde1309cd05be69a177d6da728186a67726205571096",
    "variants_003.dxf": "5bbfe37f14dc60c4fc03b4f616d0f95294f79341a254cbb5c1f1ea20f008d4b0",
}
DATES = {b"$TDCREATE", b"$TDUCREATE", b"$TDUPDATE", b"$TDUUPDATE"}
GUIDS = {b"$FINGERPRINTGUID", b"$VERSIONGUID"}
CODE = re.compile(rb"  [0-9]| [1-9][0-9]|[1-9][0-9]{2,3}")
DATE = re.compile(rb"[0-9]+(?:\.[0-9]+)?")
GUID = re.compile(rb"\{[0-9A-F]{8}(?:-[0-9A-F]{4}){3}-[0-9A-F]{12}\}")


def normalized(data):
    """Parse the writer's CRLF code/value pairs without trimming any drawing text."""
    lines = data.split(b"\r\n")
    if (lines[:4] != [b"  0", b"SECTION", b"  2", b"HEADER"] or
            lines[-3:] != [b"  0", b"EOF", b""] or len(lines) % 2 != 1):
        raise ValueError("Expected a complete splan2dxf file with HEADER and EOF")
    seen = set()
    header = True
    for i in range(4, len(lines) - 1, 2):
        code, value = lines[i], lines[i + 1]
        if not CODE.fullmatch(code) or b"\n" in value or b"\r" in value:
            raise ValueError(f"Malformed DXF pair at line {i + 1}")
        if not header:
            continue
        if code == b"  0":
            if value != b"ENDSEC" or seen != DATES | GUIDS:
                raise ValueError("Incomplete HEADER or missing generated fields")
            header = False
        elif code == b"  9" and (value in DATES or value in GUIDS):
            tag, pattern = (b" 40", DATE) if value in DATES else (b"  2", GUID)
            if (value in seen or lines[i + 2] != tag or not pattern.fullmatch(lines[i + 3])
                    or lines[i + 4] not in (b"  9", b"  0")):
                raise ValueError(f"Duplicate or malformed HEADER field {value!r}")
            seen.add(value)
            lines[i + 3] = b"<metadata>"
    return b"\r\n".join(lines)


def check_reference(name, data):
    actual = sha256(normalized(data)).hexdigest()
    if actual != BASELINE[name]:
        raise AssertionError(f"{name} differs from its reference: {actual}")


def controls(data):
    """Edit only a temporary copy. Ordinary header fields must still compare."""
    start = data.index(b"  0\r\nGROUP\r\n")
    end = data.index(b"\r\n  0\r\n", start) + 2
    expected = normalized(data)
    for reason, changed in (
        ("header", data.replace(b"$ACADVER\r\n  1\r\nAC1024", b"$ACADVER\r\n  1\r\nAC1027", 1)),
        ("label", data.replace(b"  1\r\nR1\r\n", b"  1\r\nR2\r\n", 1)),
        ("endpoint", data.replace(b" 11\r\n32.5\r\n", b" 11\r\n32.6\r\n", 1)),
        ("group", data[:start] + data[end:]),
    ):
        if normalized(changed) == expected:
            raise AssertionError(f"Missed changed {reason} in demo.dxf")
    print("PASS  Detected a changed DXF version, a changed label, a moved endpoint and a missing group")


def exports(folder):
    return {p.relative_to(folder).as_posix(): p for p in folder.rglob("*")
            if p.is_file() and p.suffix.lower() in (".dxf", ".bmp")}


def compare(old, new):
    if not old.is_dir() or not new.is_dir() or old.samefile(new):
        raise ValueError("Supply two different export folders")
    first, second = exports(old), exports(new)
    if first.keys() != second.keys():
        raise AssertionError(f"Different file sets: {sorted(first.keys() ^ second.keys())}")
    if not any(name.lower().endswith(".dxf") for name in first):
        raise ValueError("Expected at least one DXF in each folder")
    for name in sorted(first):
        a, b = first[name].read_bytes(), second[name].read_bytes()
        if name.lower().endswith(".bmp"):
            if a != b:
                raise AssertionError(f"{name} differs")
        else:
            left, right = normalized(a), normalized(b)
            if left != right:
                lines = zip_longest(left.split(b"\r\n"), right.split(b"\r\n"))
                line = next(i for i, (x, y) in enumerate(lines, 1) if x != y)
                raise AssertionError(f"{name} differs at DXF line {line}")
    print(f"PASS  {len(first)} matching DXF/BMP files")


def check(executable):
    sources = [EXAMPLES / name for name in ("demo.spl8", "indicator.spl8", "variants.spl8")]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([executable.resolve(), "--quiet", "--lang", "en", "-o", tmp, *sources],
                       check=True, stdout=subprocess.DEVNULL, timeout=60)
        output = exports(Path(tmp))
        if output.keys() != BASELINE.keys():
            raise AssertionError(f"Unexpected export set: {sorted(output)}")
        for name in BASELINE:
            check_reference(name, output[name].read_bytes())
        for name in ("demo.dxf", "indicator.dxf"):
            check_reference(name, (EXAMPLES / name).read_bytes())
        print("PASS  Five DXF sheets match their references")
        controls(output["demo.dxf"].read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("executable", nargs="?", type=Path)
    mode.add_argument("--compare", nargs=2, metavar=("OLD", "NEW"), type=Path)
    args = parser.parse_args()
    if args.compare:
        compare(*args.compare)
    else:
        check(args.executable)
