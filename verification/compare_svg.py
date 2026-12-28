"""Count DXF TEXT and GROUP records before audit on the direct and SVG examples.

demo.svg is a DXF-derived preview with a grid, not a native sPlan export.
This comparison applies only to the example and the extensions' defaults.
"""
import argparse
import io
import os
from pathlib import Path
import subprocess
import sys

import ezdxf


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def counts(data):
    # Normalize CRLF as well as LF. Do not audit or save the imported DXF.
    with io.StringIO(data.decode("utf-8"), newline=None) as stream:
        doc = ezdxf.read(stream)
    return len(doc.modelspace().query("TEXT")), len(doc.objects.query("GROUP"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extensions", type=Path, default=Path("/usr/share/inkscape/extensions"),
                        help="Inkscape 1.4 extensions directory")
    parser.add_argument("--python", default=sys.executable,
                        help="Python interpreter with the Inkscape extension dependencies")
    parser.add_argument("--pythonpath", help="override PYTHONPATH for the two extensions only")
    args = parser.parse_args()
    env = os.environ.copy()
    if args.pythonpath is not None:
        env["PYTHONPATH"] = args.pythonpath

    rows = [("demo.dxf", counts((EXAMPLES / "demo.dxf").read_bytes()))]
    for name in ("dxf12_outlines.py", "dxf_outlines.py"):
        script = args.extensions / name
        if not script.is_file():
            parser.error(f"Cannot find {script}. Set --extensions to the Inkscape extensions directory.")
        cmd = [args.python, str(script), str(EXAMPLES / "demo.svg")]
        data = subprocess.check_output(cmd, env=env, timeout=90)
        rows.append((name, counts(data)))

    print("demo.svg is a DXF-derived preview with an added grid, not a native sPlan export.")
    print(f"{'Source':<22} {'TEXT':>5} {'GROUP':>6}")
    for name, (texts, groups) in rows:
        print(f"{name:<22} {texts:>5} {groups:>6}")


if __name__ == "__main__":
    main()
