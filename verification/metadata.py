"""Replay the seven SPLAN80 layout probes from docs/COMPARISON.md."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

import ezdxf

from fixtures import integer, label, line, page, project, text


def sheet(name="Лист цепи", description="", x=(), y=(), empty=False):
    raw = page() if empty else page(line(), label("Цепь B"))
    guides = b"".join(integer(len(coords)-1) + b"".join(struct.pack("<f", v) for v in coords)
                      for coords in (y, x))
    return (text(name) + raw[len(text("Тест")):-102] + guides
            + bytes(20) + text(description) + bytes(70))


def cases():
    variables = ("AUTHOR=QA", "ID=23")
    yield "00-reference", [sheet()], ()
    yield "01-description", [sheet(description="Управление насосом №2")], ()
    yield "02-guide-x", [sheet(x=(200,))], ()
    yield "03-guide-y", [sheet(y=(20, 60))], ()
    yield "04-vars", [sheet()], variables
    yield "05-multi", [sheet("Первый", "Дополнительное описание", (2400,), (1000, 1100)),
                       sheet("Второй", empty=True), sheet("Последний", "Узел 1", (30.5,))], variables
    yield "06-large", [sheet(description="L"*301), sheet("Второй")], ()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("converter", type=Path)
    args = parser.parse_args()
    passed = sheets = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, pages, variables in cases():
            raw = project(*pages)
            source = Path(tmp, name + ".spl8")
            source.write_bytes(raw[:11] + integer(len(variables)) + b"".join(map(text, variables)) + raw[15:])
            result = subprocess.run([args.converter.resolve(), "--quiet", source], capture_output=True, timeout=30)
            drawings = sorted(Path(tmp).glob(name + "*.dxf"))
            if result.returncode or len(drawings) != len(pages):
                print("FAIL", name, result.returncode, len(drawings), "DXF")
                continue
            for index, path in enumerate(drawings):
                doc = ezdxf.readfile(path)
                audit = doc.audit()
                model = doc.modelspace()
                labels = [e.dxf.text for e in model.query("TEXT")]
                empty = name == "05-multi" and index == 1
                if (audit.errors or audit.fixes or len(model) != (0 if empty else 2)
                        or labels != ([] if empty else ["Цепь B"])):
                    raise ValueError("Unexpected geometry or metadata in " + path.name)
            print("PASS", name, len(drawings), "DXF")
            passed += 1
            sheets += len(drawings)
    print(f"{passed}/7 projects, {sheets}/10 sheets")
    if passed != 7:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
