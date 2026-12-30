// Print only clean, locally generated SVGs. The interactive image can be
// zoomed, scrolled or marked by search. Its state never enters the printout.
"use strict";
(() => {
  const button = document.getElementById("print-sheet");
  const group = document.getElementById("print-pages");
  const range = document.getElementById("print-range");
  const paper = document.getElementById("paper-size");
  const stock = document.getElementById("stock");
  const margin = document.getElementById("paper-margin");
  const marginBox = document.getElementById("margin-setting");
  const summary = document.getElementById("print-scale");
  const error = document.getElementById("print-error");
  const note = document.getElementById("print-note");
  // The portable viewer embeds the same CSS into its single HTML file.
  const style = document.getElementById("viewer-style") ?? document.querySelector('link[rel="stylesheet"]');
  let css;
  if (!button || !group || !range || !error) return;
  const subset = document.getElementById("save-selection");
  const excel = document.getElementById("save-xlsx");
  const parts = document.getElementById("save-parts");
  const status = document.getElementById("export-status");
  const copy = JSON.parse(document.getElementById("convert").dataset.messages);
  let pending, lastDownload;
  window.splanExportBusy = () => Boolean(pending);
  function resetExport() {
    pending?.abort();
    pending = null;
    if (lastDownload) URL.revokeObjectURL(lastDownload);
    lastDownload = null;
    status.hidden = true;
    status.replaceChildren();
  }

  // The export link is valid only for the visible selection. A change of
  // drawing, sheet, range or comparison mode also cancels a slow worker.
  function exportsFor(pages, selected) {
    resetExport();
    const enabled = Boolean(pages && window.splanSubset);
    subset.hidden = !enabled || pages.length < 2;
    parts.hidden = excel.hidden = !enabled;
    subset.disabled = parts.disabled = excel.disabled = !selected;
    subset.onclick = parts.onclick = excel.onclick = null;
    if (!enabled) return;
    if (!selected) {
      subset.textContent = subset.dataset.many;
      return;
    }
    const one = selected.length === 1;
    const number = selected[0] + 1;
    const label = one ? subset.dataset.one + " " + number : subset.dataset.many + " (" + selected.length + ")";
    const zip = !one || pages[selected[0]].images > 0;
    subset.textContent = label + (zip ? " · ZIP ↓" : " · DXF ↓");
    async function download(format) {
      if (pending) return;
      resetExport();
      const controller = pending = new AbortController();
      subset.disabled = parts.disabled = excel.disabled = true;
      status.hidden = false;
      const phase = document.createElement("span");
      const cancel = document.createElement("button");
      cancel.type = "button";
      cancel.textContent = copy.cancel;
      cancel.onclick = () => controller.abort();
      status.append(phase, " ", cancel);
      try {
        const ready = format === "xlsx" && window.splanParts?.workbook();
        const result = ready || await window.splanSubset(selected, format, phase, controller);
        if (pending !== controller || !document.getElementById("drawing").open) return;
        if (result.cancelled || controller.signal.aborted) { status.textContent = copy.cancelled; return; }
        if (result.cellLimit) { status.textContent = excel.dataset.cell; return; }
        if (result.partsLimit) {
          status.textContent = format === "xlsx" ? excel.dataset.limit : status.dataset.limit;
          return;
        }
        if (format && result.rows === 0) { status.textContent = status.dataset.empty; return; }
        const {data, ext, sheets} = result;
        if (sheets !== selected.length || !data?.byteLength ||
            (format ? ext !== format : !["dxf", "zip"].includes(ext))) {
          status.textContent = result.error || copy.failed;
          return;
        }
        const original = document.getElementById("save-cad").dataset.base;
        const suffix = one ? "_" + String(number).padStart(3, "0") : "_selected";
        const link = document.createElement("a");
        const type = {
          xlsx:"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
          csv:"text/csv;charset=utf-8", dxf:"image/vnd.dxf", zip:"application/zip"
        }[ext];
        link.href = lastDownload = URL.createObjectURL(new Blob([data], {type}));
        link.download = original + suffix + (format ? "_parts" : "") + "." + ext;
        link.textContent = link.download + " ↓";
        status.replaceChildren(link);
        if (format) {
          const hint = format === "xlsx" ? excel.title : parts.title;
          status.append(" · " + status.dataset.count + " " + result.rows + ". " + hint);
        }
        if (ext === "zip") status.append(" " + copy.zip);
        link.click();
      } catch {
        if (pending === controller) status.textContent = copy.failed;
      } finally {
        if (pending === controller) {
          pending = null;
          subset.disabled = parts.disabled = false;
          excel.disabled = Boolean(window.splanParts?.active() && !window.splanParts.workbook());
        }
      }
    }
    subset.onclick = () => download();
    excel.onclick = () => download("xlsx");
    parts.onclick = () => download("csv");
  }

  const output = document.createElement("div");
  output.id = "print-output";
  output.hidden = true;
  const urls = [];
  let rule;

  // Keep the requested order, printing each sheet only once.
  function selection(text, count, current) {
    if (!text) return [current];
    if (text === "*") return Array.from({length: count}, (_, i) => i);
    const sheets = new Set();
    for (const part of text.split(",")) {
      const pair = /^(\d+)(?:\s*[-–—]\s*(\d+))?$/.exec(part.trim());
      if (!pair) return null;
      const first = Number(pair[1]);
      const last = Number(pair[2] || pair[1]);
      if (first < 1 || last < 1 || first > count || last > count) return null;
      const step = first > last ? -1 : 1;
      for (let i = first; ; i += step) {
        sheets.add(i - 1);
        if (i === last) break;
      }
    }
    return Array.from(sheets);
  }

  const sizes = {a4: [210, 297], a3: [297, 420], letter: [215.9, 279.4]};
  const percent = new Intl.NumberFormat(document.documentElement.lang, {
    style: "percent", maximumFractionDigits: 2
  });

  // The example's terminal centres are 102 mm apart at 1:1.
  const pitch = document.getElementById("pitch");
  if (pitch) {
    const result = document.getElementById("actual-scale");
    pitch.oninput = () => {
      result.textContent = pitch.validity.valid
        ? result.dataset.label + " " + percent.format(pitch.valueAsNumber / 102)
        : result.dataset.error;
    };
    pitch.oninput();
  }

  // Keep small drawings at their original size. Fit the whole sheet, including
  // the frame. Margins are a minimum on each side of the centred drawing.
  function layout(page) {
    const {width, height} = page;
    if (paper.value === "source") return {width, height, scale: 1};
    const [short, long] = sizes[paper.value];
    const w = width > height ? long : short;
    const h = width > height ? short : long;
    const inset = 2 * margin.valueAsNumber;
    return {width: w, height: h, scale: Math.min(1, (w-inset)/width, (h-inset)/height)};
  }

  // A mixed selection can have a different fit factor on each sheet.
  function clear() {
    window.splanRulerScale?.();
    button.disabled = true;
    error.textContent = "";
    summary.textContent = "";
    margin.removeAttribute("aria-invalid");
    if (note) note.textContent = "";
    range.removeAttribute("aria-invalid");
    if (rule !== undefined) css.deleteRule(rule);
    rule = undefined;
    for (const image of output.children) {
      image.onload = image.onerror = null;
      image.removeAttribute("src");
    }
    output.remove();
    output.replaceChildren();
    for (const url of urls) URL.revokeObjectURL(url);
    urls.length = 0;
  }

  function fail(index) {
    clear();
    range.setAttribute("aria-invalid", "true");
    error.textContent = index === undefined ? error.dataset.invalid : error.dataset.missing + " " + (index + 1);
  }

  function prepare(pages, selected, current) {
    clear();
    marginBox.hidden = paper.value === "source";
    if (!marginBox.hidden && (!margin.validity.valid || !Number.isFinite(margin.valueAsNumber))) {
      margin.setAttribute("aria-invalid", "true");
      error.textContent = error.dataset.margin;
      return;
    }

    // Check the entire selection before preparing anything. Never silently
    // omit a sheet. Cap each side at 200 inches for PDF compatibility.
    for (const i of selected) {
      const page = pages[i];
      if (!page.svg || ![page.width, page.height].every(n => Number.isFinite(n) && n >= 1 && n <= 5080)) {
        return fail(i);
      }
    }

    const layouts = selected.map(i => layout(pages[i]));
    const first = layouts[0];
    const scales = layouts.map(page => page.scale);
    const low = Math.min(...scales), high = Math.max(...scales);
    const label = percent.format(low) + (low === high ? "" : " – " + percent.format(high));
    summary.textContent = summary.dataset.count + " " + selected.length + " · " +
      summary.dataset.caption + " " + label;
    if (note) {
      // Some browsers rotate the paper but reuse the first sheet's format.
      const format = p => Math.min(p.width, p.height) + "x" + Math.max(p.width, p.height);
      const mixed = layouts.some(p => format(p) !== format(first));
      const images = selected.some(i => pages[i].images || pages[i].skipped);
      note.textContent = [mixed && note.dataset.mixed, images && note.dataset.images].filter(Boolean).join(" ");
    }
    // Give the page an explicit physical box. Rounding intrinsic heights
    // can otherwise insert blank pages between different paper sizes.
    let rules = `
      @page {size:${first.width}mm ${first.height}mm; margin:0}
      body > :not(#print-output), #drawing, #drawing::backdrop {display:none!important}
      body:has(#drawing[open]) {overflow:visible}
      #print-output[hidden] {display:contents!important}
      #print-output img {display:block; break-inside:avoid}
      #print-output img + img {break-before:page}
    `;
    let remaining = selected.length;
    for (const [position, i] of selected.entries()) {
      const page = pages[i];
      const {width, height, scale} = layouts[position];
      const name = "spl" + i;
      rules += `@page ${name} {size:${width}mm ${height}mm; margin:0}
                #print-output .${name} {page:${name}; width:${width}mm; height:${height}mm}`;
      const image = new Image();
      image.className = name;
      image.onload = () => {
        if (--remaining) return;
        document.body.append(output);
        window.splanRulerScale?.(scales[selected.indexOf(current)]);
        button.disabled = false;
      };
      image.onerror = () => fail(i);
      // Fit inside a full-size SVG sheet. A narrow drawing can be less
      // than one CSS pixel across when reduced. Keep fractional coordinates
      // inside the vector image instead of rounding its bounding box.
      const w = page.width * scale, h = page.height * scale;
      const box = `x="${(width-w)/2}" y="${(height-h)/2}" width="${w}" height="${h}"`;
      const drawing = page.svg.replace(/<svg [^>]*?viewBox=/, `<svg ${box} viewBox=`);
      const sheet = `<svg xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none"
        width="${width}mm" height="${height}mm" viewBox="0 0 ${width} ${height}">${drawing}</svg>`;
      const url = URL.createObjectURL(new Blob([sheet], {type:"image/svg+xml;charset=utf-8"}));
      urls.push(url);
      image.src = url;
      output.append(image);
    }
    // Use the app's stylesheet. No new stylesheets, windows or frames.
    rule = css.insertRule("@media print {" + rules + "}", css.cssRules.length);
  }

  // Do not let the keyboard shortcut print a stale or incomplete selection.
  document.getElementById("drawing").addEventListener("keydown", event => {
    if (!(event.ctrlKey || event.metaKey) || event.code !== "KeyP" || window.splanCompare?.active) return;
    // Reveal the selected pages and any validation errors before printing.
    if (window.splanParts?.printing()) {
      event.preventDefault();
      return;
    }
    if (document.getElementById("drawing").classList.contains("expanded")) {
      document.getElementById("expand").click();
    }
    if (button.hidden || button.disabled) {
      event.preventDefault();
      if (margin.hasAttribute("aria-invalid")) margin.focus();
      else if (!group.hidden) range.focus();
    }
  });
  button.onclick = () => window.print();
  window.splanPrintSheet = (pages, current) => {
    clear();
    // The external stylesheet can finish loading after this script.
    css = style?.sheet;
    const canPrint = Boolean(css && window.print);
    stock.hidden = button.hidden = !pages || !canPrint;
    marginBox.hidden = true;
    group.hidden = !pages || pages.length < 2;
    paper.onchange = margin.oninput = range.oninput = null;
    if (!pages) {
      exportsFor(null, null);
      window.splanParts?.clear();
      return;
    }
    const refresh = selected => {
      if (!selected) return fail();
      if (!canPrint || window.splanParts?.active()) { clear(); return; }
      try { prepare(pages, selected, current); }
      catch { fail(current); }
    };
    range.oninput = () => {
      const selected = selection(range.value.trim(), pages.length, current);
      exportsFor(pages, selected);
      window.splanParts?.update(pages, selected, current);
      paper.onchange = margin.oninput = () => refresh(selected);
      refresh(selected);
    };
    range.oninput();
  };
})();
