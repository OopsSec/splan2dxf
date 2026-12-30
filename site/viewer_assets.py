"""Keep browser and single-file builds in the same dependency order."""
from pathlib import Path

SCRIPTS = (
    "counts.js", "print.js", "ruler.js", "frame-geometry.js", "frame.js",
    "preview.js", "diff.js", "compare.js", "folder.js", "app.js",
)


def styles(last):
    return "\n".join(Path("site", name + ".css").read_text(encoding="utf-8")
                     for name in ("site", "folder", "compare", "counts", "frame", last))
