"""Bundle the guide's DXF inventory, worker and samples as one offline HTML file."""
from argparse import ArgumentParser
from html import escape
import json
from pathlib import Path

from check import CHECK, sample_buttons
from offline import digest, encoded, text
from translations import PAGES
from themes import icon_variants, settings
from viewer_assets import with_font


LABELS = {
    "ru": dict(inspect_link="Проверка DXF", limit="Текстовый DXF · до 32 МиБ на файл",
               inspect_help="Выберите DXF и сравните его с копией из САПР. Файлы остаются на устройстве.",
               drop="Перетащите исходник и копию сюда вместе или по очереди.",
               count="Перетащите один или два файла DXF.",
               reset="При смене языка результаты сбросятся. Продолжить?",
               help="Как проверить масштаб и заливки", license="Лицензия"),
    "en": dict(inspect_link="DXF check", limit="Text DXF · up to 32 MiB per file",
               inspect_help="Choose a DXF and compare it with a copy saved in CAD. Both files stay on your device.",
               drop="Drop the original and the copy here together or one at a time.",
               count="Drop one or two DXF files.",
               reset="Switching languages clears the results. Continue?",
               help="How to check scale and fills", license="License"),
    "de": dict(inspect_link="DXF prüfen", limit="Text-DXF · bis 32 MiB pro Datei",
               inspect_help="Vergleichen Sie die DXF-Datei mit der im CAD-Programm gespeicherten Kopie. Beide Dateien bleiben auf Ihrem Gerät.",
               drop="Original und Kopie zusammen oder nacheinander hier ablegen.",
               count="Eine oder zwei DXF-Dateien ablegen.",
               reset="Beim Sprachwechsel werden die Ergebnisse gelöscht. Fortfahren?",
               help="Maßstab und Füllungen prüfen", license="Lizenz"),
}


def make_check(output):
    # Use the same buttons, counters and explanations as the online guide.
    guide = text("site/guide.html")
    start = guide.index('<div id="dxf-actions"')
    end = guide.index('</section>', start)
    controls = guide[start:end].replace('<noscript>{noscript}</noscript>', '')
    controls = controls.replace('<a href="{repo}/issues/new?template=compatibility.yml">{report} ↗</a>', '')
    icon = "data:image/svg+xml;base64," + encoded("res/icon.svg")
    body = text("site/offline_check.html")
    templates = []
    for lang, labels in LABELS.items():
        copy = {**PAGES[lang], **CHECK[lang], **labels}
        params = {k: escape(v) for k, v in copy.items() if isinstance(v, str)}
        params.update(theme_menu=settings(lang), icon_variants=icon_variants())
        params.update(icon=icon, license_text=escape(text("LICENSE")),
                      check_labels=escape(json.dumps(copy["errors"], ensure_ascii=False)))
        params["dxf_samples"] = sample_buttons(copy)
        params["controls"] = controls.format(**params)
        templates.append(f'<template id="ui-{lang}">{body.format(**params)}</template>')
    css = "\n".join(text(f"site/{name}.css") for name in ("site", "check", "offline_check"))
    css = with_font(css)
    # A classic blob worker can run under file:// even in browsers that
    # reject module workers from opaque origins. Keep the parser unchanged.
    worker = '"use strict";\n' + text("site/inspect.mjs").replace(
        "export function ", "function ")
    script = "\n".join(text("site/" + name) for name in ("offline_check.js", "theme.js", "check.js"))
    if "</script" in (worker + script).lower() or "</style" in css.lower():
        raise ValueError("Unexpected end tag in bundled source")
    html = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src 'none'; base-uri 'none'; form-action 'none'; worker-src blob:; font-src data:; img-src data:; style-src 'sha256-{digest(css)}'; script-src 'sha256-{digest(script)}'">
<title>splan2dxf · DXF</title>
<link rel="icon" {icon_variants()} href="{icon}">
<style>{css}</style>
</head><body>
<noscript>Enable JavaScript. Включите JavaScript. Bitte JavaScript aktivieren.</noscript>
<div id="app"></div>
{''.join(templates)}
<script type="text/plain" id="dxf-worker">{worker}</script>
<script type="application/octet-stream" id="dxf-demo">{encoded("examples/demo.dxf")}</script>
<script type="application/octet-stream" id="dxf-indicator">{encoded("examples/indicator.dxf")}</script>
<script>{script}</script>
</body></html>
"""
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_bytes(html.encode("utf-8"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("dist/DXFCheck.html"))
    make_check(parser.parse_args().output)
