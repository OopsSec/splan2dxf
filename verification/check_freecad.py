"""Check public examples via FreeCAD 1.0.0 on Debian 13, without rendering.

Run in a new process: /usr/bin/python3 verification/check_freecad.py examples
Requires Debian's FreeCAD package. No legacy DXF plugins or network access.
"""
import argparse
from collections import Counter
import math
import os
from pathlib import Path
import sys
import tempfile


def labels(path):
    # Our two fixtures use plain UTF-8 TEXT. This is not a general DXF reader.
    rows = iter(path.read_text(encoding="utf-8").splitlines())
    is_text = False
    for code, value in zip(rows, rows, strict=True):
        if int(code) == 0:
            is_text = value == "TEXT"
        elif is_text and int(code) == 1:
            yield value


def check(doc, path, radius, centers, count):
    import Part

    texts = [o for o in doc.Objects if "Text" in o.PropertiesList]
    source = Counter(labels(path))
    actual = Counter(o.Text[0] for o in texts if len(o.Text) == 1)
    if len(texts) != count or actual != source or actual.total() != count:
        raise ValueError(f"{path.name}: expected {count} labels, missing {source-actual}, extra {actual-source}")
    points = []
    for obj in doc.Objects:
        if "Shape" not in obj.PropertiesList:
            continue
        for edge in obj.Shape.Edges:
            c = edge.Curve
            if isinstance(c, Part.Circle) and edge.isClosed() and abs(c.Radius - radius) < .001:
                points.append(tuple(c.Center))
    points.sort(key=lambda p: p[1])
    if len(points) != 2 or not all(math.dist(a, b) <= .001 for a, b in zip(points, centers)):
        raise ValueError(f"{path.name}: expected terminal centres {centers}, found {points}")
    if not math.isclose(math.dist(*points), math.dist(*centers), abs_tol=.001):
        raise ValueError(f"{path.name}: incorrect terminal spacing")
    print(f"{path.name}: {len(doc.Objects)} objects, {count} labels, {points}, {math.dist(*points):g} mm")
    # Coin scene-graph font sizes are not physical measurements of glyphs.
    return sorted((o.Text[0], o.ViewObject.FontSize.Value, o.ViewObject.ScaleMultiplier,
                   o.ViewObject.Proxy.font.size.getValue()) for o in texts)


def run(folder):
    sys.path.insert(0, "/usr/lib/freecad-python3/lib")
    import FreeCAD as App
    import FreeCADGui as Gui
    root = Path(App.getResourceDir())
    sys.path.extend(str(root / p) for p in ("Ext", "Mod/Draft", "Mod/BIM", "Mod/Part"))
    Gui.showMainWindow()
    import ImportGui
    import Draft  # noqa: F401 - register Draft text and layer support

    print("FreeCAD", ".".join(App.Version()[:3]))
    params = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Draft")
    params.SetBool("dxftext", True)
    params.SetBool("dxfUseLegacyImporter", False)
    cases = [
        ("demo", 2, [(14, 20, 0), (14, 54, 0)], 8),
        ("indicator", 1.5, [(36, 153, 0), (36, 255, 0)], 66),
    ]
    for name, radius, centers, count in cases:
        path = folder / (name + ".dxf")
        trials = []
        for scale in (1, 10):
            params.SetFloat("DefaultAnnoScaleMultiplier", float(scale))
            doc = App.newDocument(name)
            try:
                ImportGui.readDXF(str(path))
                doc.recompute()
                trials.append(check(doc, path, radius, centers, count))
            finally:
                App.closeDocument(doc.Name)
        a, b = trials
        if [t[:2] for t in a] != [t[:2] for t in b]:
            raise ValueError(f"{name}: different text or base font sizes at scales 1 and 10")
        # Report the ratio without requiring a later FreeCAD version to reproduce a bug.
        if any(not math.isfinite(t[3]) or t[3] <= 0 for t in a + b):
            raise ValueError(f"{name}: invalid scene font size")
        ratios = Counter(round(y[3] / x[3], 4) for x, y in zip(a, b))
        print(f"{name}: scale settings 1 → 10, view multipliers {set(t[2] for t in a)} → "
              f"{set(t[2] for t in b)}, scene font size ratios {dict(ratios)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=Path("examples"))
    folder = parser.parse_args().folder.resolve(strict=True)
    for name in ("demo.dxf", "indicator.dxf"):
        if not (folder / name).is_file():
            parser.error(f"missing {folder / name}")
    with tempfile.TemporaryDirectory() as home:
        os.environ.update(HOME=home, FREECAD_USER_HOME=home, QT_QPA_PLATFORM="offscreen",
                          XDG_CONFIG_HOME=home + "/config",
                          XDG_CACHE_HOME=home + "/cache", XDG_DATA_HOME=home + "/data")
        run(folder)
