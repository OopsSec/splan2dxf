"""Check the public demo through ogrinfo, without Python GDAL bindings."""
from collections import Counter
import json
import math
from pathlib import Path
import subprocess


def main():
    demo = Path(__file__).resolve().parents[1] / "examples" / "demo.dxf"
    command = ["ogrinfo", "--config", "DXF_ENCODING", "UTF-8",
               "-ro", "-al", "-json", "-features", str(demo)]
    try:
        data = json.loads(subprocess.check_output(command, timeout=30))
    except FileNotFoundError:
        raise SystemExit("Install GDAL with ogrinfo and add it to PATH.") from None
    layer, = data["layers"]
    features = layer["features"]
    if data["driverShortName"] != "DXF" or len(features) != 26:
        raise SystemExit("Expected 26 demo features from the GDAL DXF driver.")

    labels = Counter(f["properties"]["Text"] for f in features
                     if f["properties"]["Layer"] == "SP_TEXT")
    expected = Counter(["+5 В", "GND", "S1", "Ключ", "R1", "330 Ω", "VD1", "Красный"])
    if labels != expected:
        raise SystemExit(f"Unexpected demo labels: {labels}")

    # GDAL approximates circles with line strings. The two leftmost circles
    # mark the terminals. Use their bounding boxes, independent of vertex order.
    centers = []
    for feature in features:
        if "AcDbCircle" not in feature["properties"].get("SubClasses", ""):
            continue
        points = feature["geometry"]["coordinates"]
        centers.append(tuple((min(axis) + max(axis)) / 2 for axis in list(zip(*points))[:2]))
    if len(centers) != 4 or not math.isclose(math.dist(*sorted(centers)[:2]), 34, abs_tol=1e-6):
        raise SystemExit(f"Expected four circles and a 34 mm terminal spacing, got {centers}")
    print("PASS  GDAL read 26 features, all 8 labels and 34 mm terminal spacing.")


if __name__ == "__main__":
    main()
