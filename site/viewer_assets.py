"""Keep browser and single-file builds in the same dependency order."""
from base64 import b64encode
from pathlib import Path

# The converter puts both sample actions next to the dimensioned drawing.
DEMO_BUTTON = '<button class="demo" id="demo" disabled>{trydemo}</button>'

SCRIPTS = (
    "search.js", "counts.js", "print.js", "ruler.js", "frame-geometry.js", "frame.js",
    "preview.js", "diff.js", "compare.js", "folder.js", "app.js",
)


def with_font(css):
    """Keep the font and its licence together, including in portable HTML."""
    fonts = Path("site/fonts")
    licence = (fonts / "OFL.txt").read_text(encoding="utf-8")
    data = b64encode((fonts / "montserrat.woff2").read_bytes()).decode("ascii")
    css += "\n" + Path("site/theme.css").read_text(encoding="utf-8")
    return (f"/* {licence}*/\n"
            "@font-face{font-family:Montserrat;font-style:normal;font-weight:100 900;"
            f"font-display:swap;src:url(data:font/woff2;base64,{data}) format('woff2')}}\n"
            + css)


def styles(last):
    css = "\n".join(Path("site", name + ".css").read_text(encoding="utf-8")
                   for name in ("site", "folder", "compare", "counts", "frame", last))
    return with_font(css)
