"""Notify IndexNow only about changed public splan2dxf pages after deployment."""

import json
import os
from pathlib import Path
import re
import secrets
import sys
import time
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from routes import COMPARE, GUIDE, HOME, LAB, PARTS, PDF, VIEW

REPOSITORY = "aleksandrgapeev824/splan2dxf"
HOST = "aleksandrgapeev824.github.io"
BASE = f"https://{HOST}/splan2dxf/"
KEY_URL = BASE + "indexnow.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
PAGES = {**HOME, **{"compare-" + lang: path for lang, path in COMPARE.items()}, **{"guide-" + lang: path for lang, path in GUIDE.items()},
         **{"lab-" + lang: path for lang, path in LAB.items()},
         **{"parts-" + lang: path for lang, path in PARTS.items()},
         **{"pdf-" + lang: path for lang, path in PDF.items()},
         **{"view-" + lang: path for lang, path in VIEW.items()}}
SITE = Path("build/pages")
KEY = re.compile(r"[0-9a-f]{32}")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


http = build_opener(NoRedirect)


def fetch(url, limit):
    request = Request(url, headers={"Cache-Control": "no-cache", "Accept-Encoding": "identity"})
    try:
        with http.open(request, timeout=8) as response:
            if response.status != 200:
                raise OSError(f"HTTP {response.status}")
            return response.read(limit + 1)
    except HTTPError as exc:
        if exc.code != 404:
            raise
        exc.close()
        return None


def public_key(expected=None):
    # Reuse the current key. After deployment a new key can take time to
    # reach the public Pages endpoint. Retry reads only, never the POST.
    for delay in (0, 5, 15):
        if delay:
            time.sleep(delay)
        try:
            data = fetch(KEY_URL, 128)
        except (OSError, HTTPException):
            continue
        if data is None and expected is None:
            return None
        if data is not None:
            key = data.decode("ascii").strip()
            if KEY.fullmatch(key) and (expected is None or key == expected):
                return key
    raise ValueError("Could not verify the public IndexNow key")


def prepare():
    # Option 2 scopes this public verification file to /splan2dxf/.
    key = public_key() or secrets.token_hex(16)
    (SITE / "indexnow.txt").write_text(key, encoding="utf-8")
    changed = []
    for lang, subdir in PAGES.items():
        try:
            content = (SITE / subdir / "index.html").read_bytes()
            if fetch(BASE + subdir, len(content)) != content:
                changed.append(lang)
        except (OSError, HTTPException) as exc:
            print(f"::warning::IndexNow skipped {lang} comparison ({exc})")
    if changed:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print("changed=" + " ".join(changed), file=output)
            print("key=" + key, file=output)
    print(f"IndexNow: {len(changed)} new or changed pages.")


def submit():
    changed = os.environ["INDEXNOW_CHANGED"].split()
    if not changed:
        return
    key = os.environ["INDEXNOW_KEY"]
    if not KEY.fullmatch(key) or not set(changed).issubset(PAGES):
        raise ValueError("Invalid IndexNow deployment metadata")

    public_key(expected=key)
    urls = [BASE + subdir for lang, subdir in PAGES.items() if lang in changed]
    payload = {"host": HOST, "key": key, "keyLocation": KEY_URL, "urlList": urls}
    request = Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with http.open(request, timeout=10) as response:
        if response.status not in (200, 202):
            raise OSError(f"IndexNow returned HTTP {response.status}")
        print(f"IndexNow received {len(urls)} URLs (HTTP {response.status}).")


def main():
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or os.getenv("GITHUB_REPOSITORY") != REPOSITORY
        or os.getenv("GITHUB_REF") != "refs/heads/main"
        or os.getenv("GITHUB_EVENT_NAME") not in ("push", "workflow_dispatch")
    ):
        return
    if sys.argv[1:] == ["prepare"]:
        prepare()
    elif sys.argv[1:] == ["submit"]:
        submit()
    else:
        raise ValueError("Expected prepare or submit")


if __name__ == "__main__":
    try:
        main()
    except (OSError, HTTPException, ValueError, KeyError) as exc:
        print(f"::warning::IndexNow skipped ({exc})")
