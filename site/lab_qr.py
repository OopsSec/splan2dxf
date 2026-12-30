"""Regenerate the three static QR codes with qrcode 8.3.1. Run from the repo root."""
from itertools import groupby
from pathlib import Path

import qrcode

from build import BASE
from routes import LAB


def code(url):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    size = len(matrix)
    rows = []
    for y, row in enumerate(matrix):
        x = 0
        runs = []
        for dark, span in groupby(row):
            n = len(list(span))
            if dark:
                runs.append(f"M{x} {y}h{n}v1h-{n}z")
            x += n
        if runs:
            rows.append("".join(runs))
    path = "\n".join(rows)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size*12}" height="{size*12}">\n'
            f'<title>{url}</title>\n<rect width="100%" height="100%" fill="white"/>\n'
            f'<path shape-rendering="crispEdges" d="{path}"/>\n</svg>\n')


if __name__ == "__main__":
    for lang, route in LAB.items():
        Path(f"site/lab-{lang}.svg").write_text(code(BASE + route), encoding="utf-8", newline="\n")
