"""Build only the public assets. Run from the repository root."""
import base64
import hashlib
import json
import os
import shutil
import subprocess
from html import escape
from pathlib import Path

from translations import PAGES

BASE = "https://aleksandrgapeev824.github.io/splan2dxf/"
REPO = "https://github.com/aleksandrgapeev824/splan2dxf"
ZIP = REPO + "/releases/latest/download/SPlan8ToDXF_Win64.zip"
OUT = Path("build/pages")
URLS = {lang: BASE + ("" if lang == "en" else lang + "/") for lang in PAGES}
ALTERNATES = {**URLS, "x-default": BASE}
TEMPLATE = Path("site/page.html").read_text(encoding="utf-8")


def render(lang, text):
    prefix = "" if lang == "en" else "../"
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{key}" href="{url}"/>'
        for key, url in ALTERNATES.items()
    )
    choices = []
    for key in PAGES:
        link = prefix + ("./" if key == "en" else key + "/")
        current = ' aria-current="page"' if key == lang else ""
        choices.append(f'<a href="{link}" hreflang="{key}" lang="{key}"{current}>{key.upper()}</a>')
    faq_items = "\n".join(
        f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>"
        for q, a in text["answers"]
    )
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "SoftwareApplication",
        "name": "splan2dxf", "url": URLS[lang], "description": text["description"],
        "inLanguage": lang, "applicationCategory": "DesignApplication",
        "operatingSystem": "Web, Windows x64", "downloadUrl": ZIP,
        "license": REPO + "/blob/main/LICENSE", "image": BASE + "social.png",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }, ensure_ascii=False).replace("<", r"\u003c")
    digest = base64.b64encode(hashlib.sha256(schema.encode()).digest()).decode()
    return TEMPLATE.format(
        **{k: escape(v) for k, v in text.items() if isinstance(v, str)},
        lang=lang, base=BASE, canonical=URLS[lang], repo=REPO, zip=ZIP, path=prefix,
        css=hashlib.sha256((OUT / "site.css").read_bytes()).hexdigest()[:12],
        app=hashlib.sha256((OUT / "app.js").read_bytes()).hexdigest()[:12],
        handout=('<a href="../splan2dxf-ru.png" download>Практикум с QR-кодом ↓</a>' if lang == "ru" else ""),
        choices="".join(choices), alternates=alternates, schema=schema, digest=digest,
        faq_items=faq_items, messages=escape(json.dumps(text["status"], ensure_ascii=False)),
        anchor="русский" if lang == "ru" else "english",
        locale={"en": "en_US", "ru": "ru_RU", "de": "de_DE"}[lang],
    )


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for src in ("res/icon.svg", "site/site.css", "site/app.js", "site/worker.js",
                "site/social.png", "examples/demo.spl8", "examples/demo.dxf",
                "examples/demo.svg", "docs/splan2dxf-ru.png", "docs/splan2dxf-ru.svg", "NOTICES.txt", "LICENSE"):
        shutil.copyfile(src, OUT / Path(src).name)
    goroot = Path(subprocess.check_output(["go", "env", "GOROOT"], text=True).strip())
    shutil.copyfile(goroot / "lib/wasm/wasm_exec.js", OUT / "wasm_exec.js")
    subprocess.run([
        "go", "build", "-trimpath", "-buildvcs=false", "-ldflags=-s -w",
        "-o", str(OUT / "converter.wasm"), "reader.go", "bitmap.go", "dxf.go",
        "markers.go", "locale.go", "web_wasm.go",
    ], env={**os.environ, "GOOS": "js", "GOARCH": "wasm", "CGO_ENABLED": "0"}, check=True)
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
               'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang, text in PAGES.items():
        page = OUT / URLS[lang].removeprefix(BASE) / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(render(lang, text), encoding="utf-8", newline="\n")
        sitemap.append(f'<url><loc>{URLS[lang]}</loc>')
        for key, url in ALTERNATES.items():
            sitemap.append(f'<xhtml:link rel="alternate" hreflang="{key}" href="{url}"/>')
        sitemap.append("</url>")
    sitemap.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
