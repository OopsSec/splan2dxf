"""Build only the public assets. Run from the repository root."""
import base64
import hashlib
import json
import os
import shutil
import subprocess
from html import escape
from pathlib import Path

from guides import GUIDES
from routes import GUIDE, HOME
from translations import PAGES

BASE = "https://aleksandrgapeev824.github.io/splan2dxf/"
REPO = "https://github.com/aleksandrgapeev824/splan2dxf"
ZIP = REPO + "/releases/latest/download/SPlan8ToDXF_Win64.zip"
OUT = Path("build/pages")
HEAD = Path("site/head.html").read_text(encoding="utf-8")


def revision(*files):
    digest = hashlib.sha256()
    for name in files:
        digest.update((OUT / name).read_bytes())
    return digest.hexdigest()[:12]


def render(lang, routes, template, schema_type, alternates, assets):
    is_app = schema_type == "SoftwareApplication"
    text = PAGES[lang].copy()
    if not is_app:
        text.update(GUIDES[lang])
    prefix = "../" * routes[lang].count("/")
    canonical = BASE + routes[lang]
    choices = []
    for key, route in routes.items():
        link = prefix + (route or "./")
        current = ' aria-current="page"' if key == lang else ""
        choices.append(f'<a href="{link}" hreflang="{key}" lang="{key}"{current}>{key.upper()}</a>')
    meta = {
        "@context": "https://schema.org", "@type": schema_type,
        "url": canonical, "description": text["description"],
        "inLanguage": lang, "image": BASE + "social.png",
    }
    if is_app:
        meta.update({
            "name": "splan2dxf", "applicationCategory": "DesignApplication",
            "operatingSystem": "Web, Windows x64", "downloadUrl": ZIP,
            "license": REPO + "/blob/main/LICENSE",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        })
    else:
        meta.update({"headline": text["title"], "mainEntityOfPage": canonical,
                     "author": {"@type": "Organization", "name": "splan2dxf", "url": REPO}})
    schema = json.dumps(meta, ensure_ascii=False).replace("<", r"\u003c")
    digest = base64.b64encode(hashlib.sha256(schema.encode()).digest()).decode()
    params = dict(
        **{k: escape(v) for k, v in text.items() if isinstance(v, str)},
        **assets,
        lang=lang, base=BASE, canonical=canonical, repo=REPO, zip=ZIP, path=prefix,
        home=prefix + (HOME[lang] or "./"), guide_path=GUIDE[lang].removeprefix(HOME[lang]),
        choices="".join(choices), alternates=alternates, schema=schema, digest=digest,
        anchor="русский" if lang == "ru" else "english",
        locale={"en": "en_US", "ru": "ru_RU", "de": "de_DE"}[lang],
        og_type="website" if is_app else "article",
        manual="https://www.abacom-online.de/PDF/sPlan80_" + ("DE.pdf#page=97" if lang == "de" else "UK.pdf#page=94"),
    )
    if is_app:
        params.update(
            handout=('<a href="../splan2dxf-ru.png" download>Практикум с QR-кодом ↓</a>' if lang == "ru" else ""),
            messages=escape(json.dumps(text["status"], ensure_ascii=False)),
            faq_items="\n".join(
                f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>"
                for q, a in text["answers"]
            ),
        )
    return template.format(head=HEAD.format(**params), **params)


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
    assets = dict(css=revision("site.css"), app=revision("app.js"),
                  engine=revision("worker.js", "wasm_exec.js", "converter.wasm"))
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
               'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for routes, name, schema_type in (
        (HOME, "page.html", "SoftwareApplication"),
        (GUIDE, "guide.html", "TechArticle"),
    ):
        template = (Path("site") / name).read_text(encoding="utf-8")
        alternates = [f'rel="alternate" hreflang="{key}" href="{BASE}{path}"'
                      for key, path in {**routes, "x-default": routes["en"]}.items()]
        links = "\n".join(f"<link {tag}/>" for tag in alternates)
        for lang, route in routes.items():
            page = OUT / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            html = render(lang, routes, template, schema_type, links, assets)
            page.write_text(html, encoding="utf-8", newline="\n")
            sitemap.append(f'<url><loc>{BASE}{route}</loc>')
            sitemap.extend(f"<xhtml:link {tag}/>" for tag in alternates)
            sitemap.append("</url>")
    sitemap.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
