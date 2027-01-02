"""Check the generated Pages tree and its internal links without network access."""
import argparse
from collections import defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

SOURCE = Path(__file__).resolve().parents[1]
OWNER = "OopsSec"
REPO = f"https://github.com/{OWNER}/splan2dxf"
BASE = f"https://{OWNER.lower()}.github.io/splan2dxf/"
PROJECT_LINK = re.compile(
    r"(?<![\w.-])(?:github\.com[/:]|raw\.githubusercontent\.com/|img\.shields\.io/github/stars/)"
    r"([\w-]+)/splan2dxf\b", re.I)
SITE_LINK = re.compile(r"""(?<![\w.-])(?:https?://)?[\w-]+\.github\.io/splan2dxf\b[^\s<>"')\x60\]]*""", re.I)
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def alternates(tags):
    links = {}
    for tag in tags:
        lang = tag.get("hreflang")
        check(lang not in links, f"duplicate hreflang {lang}")
        links[lang] = tag.get("href")
    check(set(links) == {"en", "de", "ru", "x-default"}, "incomplete hreflang set")
    check(links["x-default"] == links["en"], "x-default must point to English")
    return links


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.sharing = False
        self.destinations = []
        self.alts = []
        self.fields = defaultdict(list)
        self.themes = []
        self.templates = 0
        self.capture = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        # Inert template children may repeat IDs used by other languages.
        if not self.templates:
            if "id" in a:
                ident = a["id"]
                check(ident and ident not in self.ids, f"empty or duplicate ID {ident!r}")
                self.ids.add(ident)
            if tag == "input" and a.get("name") == "theme":
                check(a.get("type") == "radio", "expected theme radio button")
                self.themes.append((a.get("value"), "checked" in a))
            if tag == "select":
                self.sharing = a.get("id") == "share-target"
            if tag == "option" and self.sharing:
                self.destinations.append(a.get("value"))
            if tag == "html":
                self.fields["lang"].append(a.get("lang"))
            elif tag in ("title", "h1"):
                self.capture = tag
                self.fields[tag].append("")
            elif tag == "link":
                if a.get("rel") == "alternate":
                    self.alts.append(a)
                elif a.get("rel") in ("canonical", "sitemap"):
                    self.fields[a["rel"]].append(a.get("href"))
            elif tag == "meta":
                key = (a.get("name") or a.get("property") or "").lower()
                value = a.get("content", "")
                self.fields[key].append(value)
                if key in ("robots", "googlebot"):
                    directives = set(value.lower().replace(",", " ").split())
                    check(not directives & {"noindex", "none", "nofollow"}, f"{key} blocks indexing or links")
                if key == "og:image":
                    self.refs.append((tag, value))
            for attr in ("href", "src", "poster", "data-worker", "data-demo", "data-indicator",
                         "data-graphite", "data-classic"):
                if attr in a:
                    self.refs.append((tag, a[attr]))
        if tag == "template":
            self.templates += 1

    def handle_data(self, data):
        if self.capture:
            self.fields[self.capture][-1] += data

    def handle_endtag(self, tag):
        if tag == "select":
            self.sharing = False
        if tag == self.capture:
            self.capture = None
        if tag == "template":
            self.templates -= 1

    def one(self, name):
        values = self.fields[name]
        check(len(values) == 1 and (values[0] or "").strip(), f"expected exactly one non-empty {name}")
        return values[0]


def internal_target(root, url, ref):
    check(ref and ref.strip(), "empty static URL")
    target = urlsplit(urljoin(url, ref))
    if target.hostname != urlsplit(BASE).hostname:
        # A previous Pages host would otherwise be skipped as an external link.
        if (target.hostname or "").endswith(".github.io"):
            check(target.path.strip("/").split("/")[0] != "splan2dxf", f"wrong project host {ref!r}")
        return None, ""
    path = target._replace(query="", fragment="").geturl()
    check(path.startswith(BASE), f"URL outside project {ref!r}")
    local = root / unquote(path[len(BASE):])
    if local.is_dir():
        local /= "index.html"
    check(local.resolve().is_relative_to(root) and local.is_file(), f"missing local target {ref!r}")
    return local, unquote(target.fragment)


def check_fragment(dest, fragment, ref):
    # Some fragments trigger the built-in samples instead of scrolling to an ID.
    action = {"demo": "sample-sheet", "sheets": "variants", "compare": "compare-demo",
              "a4": "indicator", "frame": "frame-demo", "spl7": "relay"}
    command = "drawing" in dest.ids and action.get(fragment) in dest.ids
    samples = {"demo": "try-dxf", "indicator": "try-indicator"}
    inspector = "inspect" in dest.ids and samples.get(fragment) in dest.ids
    check(not fragment or fragment in dest.ids or command or inspector, f"missing anchor {ref!r}")


def audit_project_links(root, pages):
    # Check published material as well as links inside rendered navigation.
    files = [SOURCE / "go.mod", SOURCE / "main.go", *SOURCE.glob("*.md")]
    for folder in (".github", "docs", "examples", "site", "verification", "bucket"):
        files.extend(p for p in (SOURCE / folder).rglob("*")
                     if p.suffix in {".md", ".txt", ".yml", ".json", ".svg"})
    files.extend(root.rglob("*.html"))
    destinations = set()
    for path in files:
        content = path.read_text(encoding="utf-8")
        for match in PROJECT_LINK.finditer(content):
            check(match[1] == OWNER, f"{path}: wrong repository owner in {match[0]!r}")
        for ref in SITE_LINK.findall(content):
            # Printed handouts may omit the protocol in the visible address.
            ref = ref.rstrip(".,")
            if "://" not in ref:
                ref = "https://" + ref
            if ref in destinations:
                continue
            check(ref.startswith(BASE), f"{path}: expected {BASE} in {ref!r}")
            try:
                target, fragment = internal_target(root, BASE, ref)
                if target in pages:
                    check_fragment(pages[target], fragment, ref)
            except ValueError as exc:
                raise ValueError(f"{path}: {exc}") from exc
            destinations.add(ref)

    manifest = json.loads((SOURCE / "bucket/splan2dxf.json").read_text(encoding="utf-8"))
    # Scoop may lag VERSION until the release ZIP has been independently verified.
    archive = f"{REPO}/releases/download/v{manifest['version']}/SPlan8ToDXF_Win64.zip"
    check(manifest["homepage"] == REPO, "wrong Scoop homepage")
    check(manifest["architecture"]["64bit"]["url"] == archive, "wrong Scoop release URL")
    print(f"PASS  project links in {len(files)} files, {len(destinations)} distinct Pages URLs and Scoop")


def audit(root):
    root = root.resolve()
    sitemap = {}
    for entry in ET.parse(root / "sitemap.xml").findall("sm:url", NS):
        url = entry.findtext("sm:loc", namespaces=NS)
        check(url and url not in sitemap, f"empty or duplicate sitemap URL {url}")
        sitemap[url] = alternates(t.attrib for t in entry.findall("x:link[@rel='alternate']", NS))
    pages = {}
    for path in sorted(root.rglob("index.html")):
        try:
            pages[path] = Page(path)
        except ValueError as exc:
            raise ValueError(f"{path.relative_to(root)}: {exc}") from exc
    urls = {path: BASE + path.relative_to(root).as_posix().removesuffix("index.html") for path in pages}
    expected = set(urls.values())
    check(BASE in expected and set(sitemap) == expected, f"sitemap mismatch {set(sitemap) ^ expected}")

    audit_project_links(root, pages)
    practice = (SOURCE / "docs/PRACTICE.md").read_text(encoding="utf-8")
    edges = defaultdict(set)
    seen = defaultdict(set)
    for path, page in pages.items():
        url = urls[path]
        try:
            page.one("h1")
            check({"settings", "settings-open", "settings-close"} <= page.ids, "missing appearance controls")
            expected_themes = [("blue", True), ("classic", False), ("graphite", False), ("mint", False)]
            check(len(page.themes) == len(expected_themes) and set(page.themes) == set(expected_themes),
                  "expected four distinct themes with blue selected")
            check(page.one("theme-color").lower() == "#00008b", "wrong browser toolbar colour")
            if "inspect" in page.ids:
                check({"try-dxf", "try-indicator", "dxf-reference"} <= page.ids, "missing DXF sample controls")
                check(f"]({url}#indicator)" in practice, "missing A4 deep link in docs/PRACTICE.md")
            for name in ("title", "description"):
                value = page.one(name)
                check(value not in seen[name], f"duplicate {name}")
                seen[name].add(value)
            for key in ("canonical", "og:url"):
                check(page.one(key) == url, f"incorrect {key}")
            page.one("og:image")
            check(page.one("sitemap") == BASE + "sitemap.xml", "wrong sitemap URL")
            links = alternates(page.alts)
            check(links == sitemap[url], "HTML and sitemap alternates differ")
            check(links.get(page.one("lang")) == url, "missing self-referencing hreflang")
            check(all(sitemap.get(v) == links for v in links.values()), "non-reciprocal alternate")
            lab = "lab-report" in page.ids
            kompas = "terminal-reading" in page.ids
            if kompas:
                count = 13
                check({"trial", "kompas-note", "indicator", "save-unframed", "steps", "formats"} <= page.ids,
                      "missing CAD checks")
                for fragment in ("#trial", "#a4", "#steps", "#formats"):
                    check(url + fragment in page.destinations, f"missing KOMPAS share link {fragment}")
            else:
                count = 11 if lab or "autocad" in page.ids else 10
                if "frame-demo" in page.ids:
                    count = 12
                    check("relay" in page.ids and url + "#spl7" in page.destinations, "missing SPL7 example")
                check(any("kompas/" in ref for ref in page.destinations), "missing KOMPAS link")
            if url in (BASE, BASE + "ru/", BASE + "de/"):
                count += 1
                check({"challenge", "share-trial"} <= page.ids and url + "#challenge" in page.destinations,
                      "missing community tests or public link")
            check(any(ref.endswith("#autocad") for ref in page.destinations), "missing AutoCAD link")
            check(len(set(page.destinations)) == len(page.destinations) == count, "missing or duplicate share links")
            if lab:
                check(page.destinations[-2:] == [url + "#worksheet", url + "#eskd"], "missing A4 links")
                check(page.one("og:image") == page.one("twitter:image") == BASE + "lab-card.png", "wrong lab card")
                check(page.one("og:image:alt") == page.one("twitter:image:alt"), "inconsistent card description")
                check(f"]({url})" in practice, "missing lab in docs/PRACTICE.md")
            else:
                lesson, _ = internal_target(root, url, page.destinations[-1])
                check(lesson in pages and "lab-report" in pages[lesson].ids, "missing lab in share menu")
            check(page.destinations[0] == url, "share link must default to the canonical page")
            for ref in page.destinations:
                check(ref.startswith(BASE) and not urlsplit(ref).query, f"unexpected share URL {ref}")
                target, _ = internal_target(root, url, ref)
                check(target in pages and pages[target].one("lang") == page.one("lang"), f"wrong language {ref}")
                page.refs.append(("option", ref))
            for tag, ref in page.refs:
                target, fragment = internal_target(root, url, ref)
                if target in pages:
                    if tag == "a":
                        edges[path].add(target)
                    check_fragment(pages[target], fragment, ref)
        except ValueError as exc:
            raise ValueError(f"{url}: {exc}") from exc

    # Sitemap and head links should not mask a page that visitors cannot reach.
    reached = set()
    todo = [root / "index.html"]
    while todo:
        path = todo.pop()
        reached.add(path)
        todo.extend(edges[path] - reached)
    missing = sorted(urls[path] for path in pages.keys() - reached)
    check(not missing, f"unreachable from homepage {missing}")
    print(f"PASS  {len(pages)} pages, sitemap, languages, metadata, IDs and static links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path("build/pages"))
    try:
        audit(parser.parse_args().directory)
    except (OSError, ET.ParseError, ValueError) as error:
        raise SystemExit(f"FAIL  {error}") from error
