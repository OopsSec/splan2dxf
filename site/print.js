// Print only clean, locally generated SVGs. The interactive image can be
// zoomed, scrolled or marked by search. Its state never enters the printout.
"use strict";
(() => {
  const button = document.getElementById("print-sheet");
  const group = document.getElementById("print-pages");
  const range = document.getElementById("print-range");
  const error = document.getElementById("print-error");
  const note = document.getElementById("print-note");
  // The portable viewer embeds the same CSS into its single HTML file.
  const css = document.getElementById("viewer-style")?.sheet ?? document.querySelector('link[rel="stylesheet"]')?.sheet;
  if (!button || !group || !range || !error || !css || !window.print) return;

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
      if (first < 1 || last < first || last > count) return null;
      for (let i = first; i <= last; i++) sheets.add(i - 1);
    }
    return Array.from(sheets);
  }

  function clear() {
    button.disabled = true;
    error.textContent = "";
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

  function prepare(pages, current, original) {
    clear();
    const selected = selection(range.value.trim(), pages.length, current);
    if (!selected) return fail();
    // Check the entire selection before preparing anything. Never silently
    // omit a sheet. Cap each side at 200 inches for PDF compatibility.
    for (const i of selected) {
      const page = pages[i];
      if (!page.svg || ![page.width, page.height].every(n => Number.isFinite(n) && n >= 1 && n <= 5080)) {
        return fail(i);
      }
    }

    const first = pages[selected[0]];
    if (note) {
      // Some browsers rotate the paper but reuse the first sheet's format.
      const format = p => Math.min(p.width, p.height) + "x" + Math.max(p.width, p.height);
      const mixed = selected.some(i => format(pages[i]) !== format(first));
      const images = selected.some(i => pages[i].images || pages[i].skipped);
      note.textContent = [mixed && note.dataset.mixed, images && note.dataset.images].filter(Boolean).join(" ");
    }
    // Preserve intrinsic SVG dimensions. Forcing width:100% can round up
    // the height in print layout and add a blank page on a size change.
    let rules = `
      @page {size:${first.width}mm ${first.height}mm; margin:0}
      body > :not(#print-output), #drawing, #drawing::backdrop {display:none!important}
      body:has(#drawing[open]) {overflow:visible}
      #print-output[hidden] {display:contents!important}
      #print-output img {display:block; max-width:100%; height:auto; break-inside:avoid}
      #print-output img + img {break-before:page}
    `;
    let remaining = selected.length;
    for (const i of selected) {
      const page = pages[i];
      const name = "spl" + i;
      rules += `@page ${name} {size:${page.width}mm ${page.height}mm; margin:0}
                #print-output .${name} {page:${name}}`;
      const image = new Image();
      image.className = name;
      image.onload = () => {
        if (--remaining) return;
        document.body.append(output);
        button.disabled = false;
      };
      image.onerror = () => fail(i);
      let url = original;
      if (i !== current) {
        url = URL.createObjectURL(new Blob([page.svg], {type:"image/svg+xml;charset=utf-8"}));
        urls.push(url);
      }
      image.src = url;
      output.append(image);
    }
    // Use the app's stylesheet. No new stylesheets, windows or frames.
    rule = css.insertRule("@media print {" + rules + "}", css.cssRules.length);
  }

  // Do not let the keyboard shortcut print a stale or incomplete selection.
  document.getElementById("drawing").addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.code === "KeyP" && (button.hidden || button.disabled)) {
      event.preventDefault();
      if (!group.hidden) range.focus();
    }
  });
  button.onclick = () => window.print();
  window.splanPrintSheet = (pages, current, original) => {
    clear();
    button.hidden = !pages;
    group.hidden = !pages || pages.length < 2;
    range.value = "";
    range.oninput = null;
    if (!pages) return;
    range.oninput = () => {
      try { prepare(pages, current, original); }
      catch { fail(current); }
    };
    range.oninput();
  };
})();
