"""Cross-check the public demo and all valid synthetic fixtures in four independent readers."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import ezdxf

sys.dont_write_bytecode = True
from fixtures import valid


def summarize(path):
    doc = ezdxf.readfile(path)
    audit = doc.audit()
    if audit.errors or audit.fixes:
        raise ValueError(f"DXF audit failed for {path.name}")
    return {e.dxf.handle: [e.dxftype(), e.dxf.layer, e.dxf.text if e.dxftype() == "TEXT" else None]
            for e in doc.modelspace()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("converter", type=Path)
    exe = parser.parse_args().converter.resolve()
    repo = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, repo / "verification/test_restore_fit.py"], check=True, timeout=90)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        shutil.copyfile(repo / "examples/demo.spl8", work / "demo.spl8")
        shutil.copyfile(repo / "examples/indicator.spl8", work / "indicator.spl8")
        for name, project in valid():
            (work / f"{name}.spl8").write_bytes(project)
        subprocess.run([exe, "--quiet", work], check=True, cwd=work, timeout=60, stdout=subprocess.DEVNULL)
        demo = work / "demo.dxf"
        summarize(demo)
        corpus = {p.name: summarize(p) for p in sorted(work.glob("*.dxf")) if p != demo}
        subprocess.run(["node", "verification/interop.mjs", demo, "--fixtures"], cwd=repo,
                       check=True, timeout=60, input=json.dumps(corpus).encode("ascii"))


if __name__ == "__main__":
    main()
