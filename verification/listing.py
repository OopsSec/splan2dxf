"""Check the Excel page with real Chromium workers. Timings are diagnostic only."""
import argparse
import csv
import os
from pathlib import Path
from statistics import median

from playwright.sync_api import expect, sync_playwright

from fixtures import BOX, FONT, head, integer, label, legacy7_project, line, page, points, project, text
from viewer import open_file
from xlsx import placed_part, serve, workbook


# Time from the file change event to the first usable table and XLSX.
# Fixture generation and Python's transfer to Chromium happen beforehand.
TRACE = """
window.jobs = [];
const schedule = window.setTimeout;
window.setTimeout = function (callback, delay, ...args) {
    if (delay === 90000 && window.expireNext) {
        window.expireNext = false;
        window.expireDrawing = callback;
    }
    return schedule(callback, delay, ...args);
};
const post = Worker.prototype.postMessage;
Worker.prototype.postMessage = function (request, ...args) {
    const job = {format: request.format || "drawing", indices: request.indices ?? null};
    jobs.push(job);
    // For cancellation only, withhold one message until the app stops its worker.
    if (window.holdNext) {
        window.holdNext = false;
        document.body.dataset.held = job.format;
        const stop = this.terminate.bind(this);
        this.terminate = () => { delete document.body.dataset.held; stop(); };
        return;
    }
    this.addEventListener("message", ({data}) => {
        if (data.phase) return;
        job.ext = data.ext;
        job.svg = (data.previews || []).filter(p => p.svg).length;
        job.info = data.sheetInfo?.length || 0;
    }, true);
    return post.call(this, request, ...args);
};
window.addEventListener("change", event => {
    if (event.target.id !== "file") return;
    jobs.length = 0;
    if (!window.measuring) return;
    const start = performance.now();
    window.readyMS = null;
    const observer = new MutationObserver(() => {
        if (!document.querySelector("#drawing[open] #save-xlsx:enabled") ||
            !document.querySelector("#count-body tr")?.getClientRects().length) return;
        window.readyMS = performance.now() - start;
        observer.disconnect();
    });
    observer.observe(document.getElementById("drawing"), {subtree:true, childList:true, attributes:true});
}, true);
"""


def schematic(count):
    # Same references, different values and sheet names. Reversed exports
    # must preserve source sheet numbers and the corresponding parts.
    wires = [line((100, 300 + y * 50), (2300, 300 + y * 50)) for y in range(24)]
    sheets = []
    for n in range(1, count + 1):
        parts = [placed_part(f"R{i}", f"{n * 100 + i} Ω", i) for i in range(1, 9)]
        sheet = page(*parts, *wires).replace(text("Тест"), text(f"Board {n}"), 1)
        sheets.append(sheet)
    return project(*sheets)


def measure(tab, count, runs, baseline):
    data = schematic(count)
    samples = []
    for _ in range(runs + 1):  # Discard one warm-up at each size.
        open_file(tab, data)
        tab.wait_for_selector("#count-body tr:first-child")
        expect(tab.locator("#save-xlsx")).to_be_enabled()
        ms, jobs = tab.evaluate("[readyMS, jobs]")
        assert ms is not None
        samples.append(ms)
        expect(tab.locator("#count-total")).to_have_text(str(8 * count))
        if baseline:
            assert [j["format"] for j in jobs] == ["drawing", "listing"], jobs
            assert jobs[0]["ext"] in ("dxf", "zip") and jobs[0]["svg"] == count, jobs
        else:
            assert jobs == [dict(format="listing", indices=None, ext="xlsx", svg=0, info=count)], jobs
    print(f"Sheets {count:3}, {len(data):7} bytes, runs {runs}, median {median(samples[1:]):.1f} ms, "
          f"jobs {[j['format'] for j in jobs]}, previews {sum(j['svg'] for j in jobs)}", flush=True)
    selected = [count, 1] if count > 1 else [1]
    if count > 1:
        tab.fill("#print-range", f"{count},1,{count}")
        expect(tab.locator("#count-total")).to_have_text("16")
    _, rows = workbook(tab)
    assert [row[:4] for row in rows] == [
        [str(n), f"Board {n}", f"R{i}", f"{n * 100 + i} Ω"] for n in selected for i in range(1, 9)
    ]
    if not baseline:
        assert tab.evaluate("jobs.every(j => j.format === 'listing' && j.ext === 'xlsx' && !j.svg)")
        expect(tab.locator("#status a[download], #save-cad[href]")).to_have_count(0)


def check_interruptions(tab):
    data = schematic(2)
    tab.click("#close")
    tab.evaluate("window.holdNext = true")
    tab.set_input_files("#file", {"name": "check.spl8", "mimeType": "application/octet-stream", "buffer": data})
    expect(tab.locator("body")).to_have_attribute("data-held", "listing")
    tab.click("#status button")
    expect(tab.locator("body[data-held]")).to_have_count(0)
    expect(tab.locator("#choose")).to_be_enabled()
    expect(tab.locator("#drawing")).to_be_hidden()
    previous = tab.evaluate("JSON.parse(document.querySelector('#convert').dataset.messages).previous")
    expect(tab.locator("#view")).to_contain_text(previous)
    tab.set_input_files("#file", {"name": "bad.spl8", "mimeType": "application/octet-stream", "buffer": b"bad"})
    expect(tab.locator("#status.error")).to_be_visible()
    expect(tab.locator("#view")).to_contain_text(previous)
    expect(tab.locator("#view")).to_contain_text("check.spl8")
    tab.click("#view")
    expect(tab.locator("#count-total")).to_have_text("16")
    expect(tab.locator("#print-range")).to_have_value("100,1,100")

    open_file(tab, data)
    tab.fill("#count-find", "201 Ω")
    link = tab.locator("#count-body td:nth-child(2) button")
    expect(link).to_have_text(["R1"])
    for action in ("cancel", "escape", "timeout", "close", "replace"):
        if action == "timeout":
            tab.evaluate("window.expireNext = true")
        tab.evaluate("window.holdNext = true")
        link.click()
        expect(tab.locator("body")).to_have_attribute("data-held", "drawing")
        if action == "cancel":
            tab.click("#drawing-cancel")
            expect(tab.locator("#count-find")).to_have_value("201 Ω")
            _, rows = workbook(tab)
            assert len(rows) == 16
            with tab.expect_download() as result:
                tab.click("#save-parts")
            with result.value.path().open(encoding="utf-8-sig", newline="") as stream:
                assert list(csv.reader(stream))[1:] == [r[:6] for r in rows]
        elif action == "escape":
            tab.keyboard.press("Escape")
            expect(tab.locator("#drawing-progress")).to_be_hidden()
            expect(link).to_have_text(["R1"])
        elif action == "timeout":
            tab.evaluate("window.expireDrawing()")
            timeout = tab.evaluate("JSON.parse(document.querySelector('#convert').dataset.messages).timeout")
            expect(tab.locator("#drawing-error")).to_have_text(timeout)
            expect(tab.locator("#save-xlsx")).to_be_enabled()
        elif action == "close":
            tab.locator("#drawing").evaluate("dialog => dialog.close()")
            expect(tab.locator("#drawing")).to_be_hidden()
            tab.click("#view")
            expect(link).to_have_text(["R1"])
        else:
            # Same file name, different bytes. The cancelled job must not
            # install the old drawing, selection or download in the new list.
            replacement = project(page(placed_part("K7", "24 V")))
            tab.evaluate("""bytes => {
                const files = new DataTransfer();
                files.items.add(new File([Uint8Array.from(bytes)], "check.spl8"));
                document.dispatchEvent(new DragEvent("drop", {dataTransfer: files}));
            }""", list(replacement))
            expect(link).to_have_text(["K7"])
            expect(tab.locator("#count-find")).to_have_value("")
            _, rows = workbook(tab)
            assert [r[2:4] for r in rows] == [["K7", "24 V"]]
        expect(tab.locator("body[data-held]")).to_have_count(0)
        expect(tab.locator("#status a[download], #save-cad[href]")).to_have_count(0)
    link.click()
    expect(tab.locator("#match")).to_have_text("1 / 1")
    expect(tab.locator("#save-cad")).to_have_attribute("download", "check.dxf")


def check_empty_and_limits(tab):
    # This file parses, but a free label containing a line break cannot
    # become DXF TEXT. Opening the drawing must leave the valid list intact.
    open_file(tab, project(page(placed_part("R5", "5 Ω"), label("A\nB"))))
    tab.click("#parts-toggle")
    expect(tab.locator("#drawing-error")).to_be_visible()
    assert workbook(tab)[1][0][2] == "R5"
    expect(tab.locator("#save-parts")).to_be_enabled()
    expect(tab.locator("#status a[download], #save-cad[href]")).to_have_count(0)
    # XLSX cannot fit this sheet name. The other sheet can still be exported.
    large = page(placed_part("R1", "1 Ω")).replace(text("Тест"), text("A" * 32768), 1)
    open_file(tab, project(large, page(placed_part("R2", "2 Ω"))))
    expect(tab.locator("#count-message")).to_have_text(tab.locator("#save-xlsx").get_attribute("data-cell"))
    expect(tab.locator("#count-search-drawing:visible, #count-all-sheets:visible")).to_have_count(0)
    expect(tab.locator("#save-xlsx")).to_be_disabled()
    tab.fill("#print-range", "2")
    _, rows = workbook(tab)
    assert [row[2] for row in rows] == ["R2"]
    assert tab.evaluate("jobs.every(j => j.format === 'listing' && !j.svg)")
    open_file(tab, project(page(line(), label("R3"))))
    expect(tab.locator("#count-message")).to_have_text(tab.locator("#export-status").get_attribute("data-empty"))
    expect(tab.locator("#save-xlsx")).to_be_disabled()
    expect(tab.locator("#save-parts")).to_be_disabled()
    expect(tab.locator("#status a[download], #save-cad[href]")).to_have_count(0)
    expect(tab.locator("#count-all-sheets")).to_be_hidden()
    tab.click("#count-search-drawing")
    expect(tab.locator("#find-label")).to_be_focused()
    tab.fill("#find-label", "R3")
    expect(tab.locator("#match")).to_have_text("1 / 1")
    expect(tab.locator("#save-cad[href]")).to_be_visible()
    # A drawn label on sheet 2 must never become an extra part.
    open_file(tab, project(page(placed_part("R1", "1 Ω")), page(line(), label("R3"))))
    tab.fill("#print-range", "2")
    tab.click("#count-search-drawing")
    expect(tab.locator("#sheet")).to_have_value("1")
    tab.click("#parts-toggle")
    expect(tab.locator("#print-range")).to_have_value("2")
    tab.click("#count-all-sheets")
    _, rows = workbook(tab)
    assert [row[2] for row in rows] == ["R1"]
    expect(tab.locator("#count-search-drawing")).to_be_hidden()
    expect(tab.locator("#count-all-sheets")).to_be_hidden()
    tab.click("#close")
    tab.set_input_files("#file", {"name": "large.spl8", "mimeType": "application/octet-stream",
                                  "buffer": project(*([page(line())] * 101))})
    expect(tab.locator("#status.error")).to_be_visible()
    expect(tab.locator("#drawing")).to_be_hidden()


def check_encoding(tab):
    # Wrap each ordinary SPLAN70 label in a component with a Cyrillic value.
    def string7(s):
        data = s.encode("cp1251")
        return integer(len(data)) + bytes([len(data)]) + data

    def label7(s):
        return (head(3) + points(*BOX) + string7(s) + FONT + bytes(5) + integer(50)
                + bytes(5) + string7("") + string7(""))

    item = (b"\x07" + integer(0) + label7("X1") + label7("<ID>")[1:] + string7("K1")
            + label7("Ключ")[1:] + bytes((0, 0, 1, 1)) + string7("") + string7("K")
            + bytes(17) + string7("") + bytes(9))
    data = legacy7_project(("A", "X1"), ("B", "X1")).replace(label7("X1"), item)
    open_file(tab, data, "check.spl7")
    expect(tab.locator("#encoding")).to_have_value("1251")
    tab.fill("#print-range", "2,1")
    expect(tab.locator("#count-body td:first-child")).to_have_text(["2", "1"])
    tab.select_option("#encoding", "1252")
    expect(tab.locator("#drawing[open] #encoding")).to_have_value("1252")
    expect(tab.locator("#print-range")).to_have_value("2,1")
    _, rows = workbook(tab)
    assert [(r[1], r[3]) for r in rows] == [("B", "Êëþ÷"), ("A", "Êëþ÷")]
    assert tab.evaluate("jobs.every(j => j.format === 'listing' && !j.svg)")
    tab.locator("#count-body td:first-child button").first.click()
    expect(tab.locator("#sheet")).to_have_value("1")
    expect(tab.locator("#save-cad[href]")).to_be_visible()
    tab.select_option("#encoding", "1251")
    expect(tab.locator("#drawing[open] #encoding")).to_have_value("1251")
    expect(tab.locator("#sheet")).to_have_value("1")
    expect(tab.locator("#print-range")).to_have_value("2,1")
    tab.fill("#find-label", "Ключ")
    expect(tab.locator("#match")).to_have_text("1 / 2")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=Path("build/pages"))
    parser.add_argument("--runs", type=int, default=3, help="Measured runs per size, after one warm-up")
    parser.add_argument("--baseline", action="store_true", help="Expect the old drawing-first sequence")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    root = args.path.resolve(strict=True)
    expect.set_options(timeout=25000)
    with serve(root) as base, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"), args=["--disable-webgl"])
        try:
            print("Chromium", browser.version)
            tab = browser.new_page()
            tab.set_default_timeout(25000)
            errors = []
            tab.on("pageerror", lambda error: errors.append(str(error)))
            tab.add_init_script(TRACE)
            tab.goto(base + "splan-to-excel/")
            tab.evaluate("window.measuring = true")
            for count in (1, 10, 100):
                measure(tab, count, args.runs, args.baseline)
            tab.evaluate("window.measuring = false")
            if not args.baseline:
                check_interruptions(tab)
                check_empty_and_limits(tab)
                check_encoding(tab)
                print("PASS cancellation, timeout, same-name drop, DXF failure, empty list, sheet limit and SPL7 code pages")
            assert not errors, errors
        finally:
            browser.close()


if __name__ == "__main__":
    main()
