"""Rebuild the README illustration from the demo's DXF rendering."""
from pathlib import Path

root = Path(__file__).resolve().parent.parent
drawing = (root / "examples/demo.svg").read_text(encoding="utf-8")
drawing = drawing.replace('width="1200" height="600"', 'x="0" y="0" width="568" height="284"')
rows = []
for number, value in enumerate((330, 470, 680)):
    y = 112 + 48 * number
    rows.append(f'''<path d="M615 {y-17}h12l5 5v15h-17z M627 {y-17}v6h5" fill="none" stroke="#55d5c1" stroke-width="1.6"/>
    <text x="648" y="{y}">00{number+1}</text><text x="827" y="{y}" text-anchor="end">{value} Ω</text>''')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="870" height="284" viewBox="0 0 870 284">
  <title>variants.spl8 · R1</title>
  <rect width="870" height="284" fill="#102e47"/>
  {drawing.strip()}
  <g font-family="DejaVu Sans Mono,monospace" font-size="20" fill="#f5f9ff">
    <text x="612" y="57" fill="#87e9dc">variants.spl8</text>
    <text x="827" y="57" text-anchor="end" font-weight="bold">R1</text>
    <path d="M610 76h222m-222 50h222m-222 48h222m-222 48h222" stroke="#43627b"/>
    {"".join(rows)}
  </g>
</svg>
'''
(root / "docs/overview.svg").write_text(svg, encoding="utf-8", newline="\n")
