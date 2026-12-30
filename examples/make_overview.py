"""Render the selected sheet of variants.spl8 and its three R1 values for GitHub."""
from pathlib import Path

root = Path(__file__).resolve().parent.parent
# All three sheets use the geometry of demo.svg. Only the R1 rating changes.
source = root / "examples"
ratings = (330, 470, 680)
project = (source / "variants.spl8").read_bytes()
names = [f"R1 · {value} Ω".encode("utf-16le") for value in ratings]
positions = [project.index(item) for item in names]
if positions != sorted(positions) or any(project.count(name) != 1 for name in names):
    raise ValueError("Review the sheet order in make_demo.variants before rendering")
drawing = (source / "demo.svg").read_text(encoding="utf-8")
if drawing.count(">330 Ω</text>") != 1:
    raise ValueError("Expected one R1 label in demo.svg")
drawing = drawing.replace('width="1200" height="600"', 'x="0" y="0" width="568" height="284"')
drawing = drawing.replace('>330 Ω</text>', f'>{ratings[1]} Ω</text>')
drawing = drawing.replace('fill="#e5f1ff"', 'fill="#ffdf83"')
drawing = drawing.replace('<text x="75.48"', '<rect x="73.5" y="32.55" width="21" height="8" fill="#ffdf83"/><text x="75.48"')
rows = []
for i, value in enumerate(ratings, 1):
    y = 43 + 71 * i
    weight = "bold" if i == 2 else "normal"
    rows.append(f'''<g font-weight="{weight}"><text x="611" y="{y}">{i:02d}</text>
      <text x="832" y="{y}" text-anchor="end">{value} Ω</text></g>''')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="870" height="284" viewBox="0 0 870 284">
  <title>variants.spl8 · R1 · 02 / 03 · {ratings[1]} Ω</title>
  <rect width="870" height="284" fill="#fff"/>
  {drawing.strip()}
  <path fill="#ffdf83" d="M569 142H869V213H569Z"/>
  <path stroke="#193554" fill="none" stroke-width="2" d="M1 1H869V283H1ZM568 1V283M568 71H869"/>
  <path stroke="#687989" fill="none" d="M568 142H869M568 213H869"/>
  <path fill="#193554" d="M580 169l10 8-10 8Z"/>
  <g font-family="Liberation Mono,DejaVu Sans Mono,monospace" font-size="23" fill="#122b41">
    <text x="591" y="43" font-size="20">variants.spl8</text>
    <text x="832" y="43" text-anchor="end" font-weight="bold">R1</text>
    {"".join(rows)}
  </g>
</svg>
'''
(root / "docs/overview.svg").write_text(svg, encoding="utf-8", newline="\n")
