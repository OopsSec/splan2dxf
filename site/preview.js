// Only display SVG produced locally by the converter. Drawing text is never
// interpreted as HTML. Search highlights are private to the current view.
"use strict";
(() => {
  const byId = id => document.getElementById(id);
  const dialog = byId("drawing");
  const open = byId("view");
  const select = byId("sheet");
  const pane = byId("paper");
  const image = byId("drawing-image");
  const save = byId("save-svg");
  const less = byId("smaller");
  const more = byId("larger");
  const search = byId("find-label");
  const match = byId("match");
  const next = byId("next-match");
  const prev = byId("prev-match");
  let primary, pages, filename, blob, marked, zoom, drag, timer;
  const all = byId("all-sheets");
  const note = byId("scope-note");
  let parsed, index, results, current;
  const normalize = text => text.normalize("NFC").toLowerCase();
  const parse = page => new DOMParser().parseFromString(page.svg, "image/svg+xml");
  const activeDoc = () => parsed ??= parse(pages[select.selectedIndex]);
  const makeImage = text => URL.createObjectURL(new Blob([text], {type: "image/svg+xml;charset=utf-8"}));

  function clearSearch() {
    clearTimeout(timer);
    timer = null;
    search.value = match.textContent = "";
    prev.disabled = next.disabled = true;
    results = [];
    note.hidden = true;
  }
  function clearImage() {
    window.splanPrintSheet?.();
    window.splanRuler?.();
    image.removeAttribute("src");
    save.removeAttribute("href");
    if (blob) URL.revokeObjectURL(blob);
    if (marked) URL.revokeObjectURL(marked);
    blob = marked = parsed = drag = null;
  }
  // Preserve fractional offsets between zoom steps. Browsers round the
  // actual scroll position, and doubling that error five times is visible.
  let left = 0, top = 0;
  const precise = (target, actual) => Math.abs(target - actual) < 1 ? target : actual;
  function scale(level, x = pane.clientWidth / 2, y = pane.clientHeight / 2) {
    const before = image.getBoundingClientRect();
    const cx = (precise(left, pane.scrollLeft) + x) / (before.width || 1);
    const cy = (precise(top, pane.scrollTop) + y) / (before.height || 1);
    zoom = Math.min(5, Math.max(0, level));
    pane.dataset.zoom = String(zoom);
    less.disabled = !zoom;
    more.disabled = zoom === 5;
    const after = image.getBoundingClientRect();
    pane.scrollLeft = left = zoom ? cx * after.width - x : 0;
    pane.scrollTop = top = zoom ? cy * after.height - y : 0;
  }
  function fitBox(w, h, cx, cy, width, height, limit = Infinity) {
    const initial = Math.min(pane.clientWidth / w, pane.clientHeight / h);
    const ideal = Math.min(pane.clientWidth * .68 / width, pane.clientHeight * .68 / height,
      Math.max(2 * initial, limit));
    scale(Math.floor(Math.log2(ideal / initial)));
    const ratio = Math.min(pane.scrollWidth / w, pane.scrollHeight / h);
    const x = Math.max(0, Math.min(w, cx)), y = Math.max(0, Math.min(h, cy));
    pane.scrollLeft = (pane.scrollWidth - pane.clientWidth) / 2 + (x - w/2) * ratio;
    pane.scrollTop = (pane.scrollHeight - pane.clientHeight) / 2 + (y - h/2) * ratio;
  }
  function show() {
    clearImage();
    const i = select.selectedIndex;
    const page = pages[i];
    byId("dimensions").textContent = page.width + " × " + page.height + " " + byId("length").dataset.unit;
    pane.classList.toggle("wide", page.width >= page.height);
    const available = Boolean(page.svg);
    pane.hidden = byId("zoom").hidden = !available;
    byId("find-tools").hidden = !available && !pages.some(p => p.svg);
    if (!available) all.checked = true;
    all.disabled = !available;
    byId("unavailable").hidden = available;
    byId("no-images").hidden = !available || !page.skipped;
    byId("has-images").hidden = !available || !page.images || !!page.skipped;
    save.hidden = !available || !!page.images;
    if (!available) return;
    blob = makeImage(page.svg);
    image.src = blob;
    if (!page.images) {
      save.href = blob;
      save.download = filename + (pages.length > 1 ? "_" + String(i+1).padStart(3, "0") : "") + ".svg";
    }
    scale(0);
    window.splanPrintSheet?.(pages, i);
    window.splanRuler?.(page, activeDoc);
  }

  // Search visible text only. Reuse the parsed sheet until the dialog closes.
  // Position a temporary rectangle in the same local coordinates as FIT text.
  function highlight(step) {
    if (marked) {
      URL.revokeObjectURL(marked);
      marked = null;
    }
    if (!results.length) {
      match.textContent = search.value.trim() ? match.dataset.empty : "";
      if (blob) image.src = blob;
      return;
    }
    current = (current + step + results.length) % results.length;
    match.textContent = (current + 1) + " / " + results.length;
    const [pageIndex, labelIndex] = results[current];
    if (pageIndex !== select.selectedIndex) {
      select.selectedIndex = pageIndex;
      show();
    }
    const text = activeDoc().getElementsByTagName("text")[labelIndex];
    const width = Number(text.getAttribute("textLength"));
    const height = Number(text.getAttribute("font-size"));
    const transform = text.getAttribute("transform");
    const rect = parsed.createElementNS("http://www.w3.org/2000/svg", "rect");
    const box = {x:-1, y:-height, width:width + 2, height:height * 1.4};
    for (const [k, v] of Object.entries({...box, transform, fill:"#ffdf63", stroke:"#b24e00", "stroke-width":.25})) {
      rect.setAttribute(k, v);
    }
    text.before(rect);
    marked = makeImage(new XMLSerializer().serializeToString(parsed.documentElement));
    rect.remove();
    image.src = marked;
    const page = pages[select.selectedIndex];
    // Fit the whole highlight after rotation or mirroring. A long label
    // can already span the sheet at the smallest zoom level.
    const m = rect.transform.baseVal.consolidate().matrix;
    const center = new DOMPoint(box.x + box.width / 2, box.y + box.height / 2).matrixTransform(m);
    fitBox(page.width, page.height, center.x, center.y,
      Math.abs(m.a) * box.width + Math.abs(m.c) * box.height,
      Math.abs(m.b) * box.width + Math.abs(m.d) * box.height,
      36 / Math.max(.1, height));
  }
  function find() {
    clearTimeout(timer);
    timer = null;
    const needle = normalize(search.value.trim());
    results = [];
    let missing = 0;
    if (needle) pages.forEach((page, i) => {
      if (!all.checked && i !== select.selectedIndex) return;
      if (!page.svg) { missing++; return; }
      // Retain just the normalized strings, never a document tree per sheet.
      if (!index[i]) {
        const doc = i === select.selectedIndex ? activeDoc() : parse(page);
        index[i] = Array.from(doc.getElementsByTagName("text"), el => normalize(el.textContent));
      }
      index[i].forEach((label, j) => {
        if (label.includes(needle)) results.push([i,j]);
      });
    });
    note.hidden = !missing;
    note.textContent = missing ? note.dataset.note + " " + missing : "";
    prev.disabled = next.disabled = results.length < 2;
    current = 0;
    highlight(0);
  }
  all.onchange = find;
  dialog.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && (event.code === "KeyF" || event.key.toLowerCase() === "f") && !byId("find-tools").hidden && !window.splanCompare?.active) {
      event.preventDefault();
      search.focus();
      search.select();
    }
  });
  search.oninput = () => { clearTimeout(timer); timer = setTimeout(find, 180); };
  search.onkeydown = event => {
    if (event.key !== "Enter") return;
    event.preventDefault();
    if (timer) find();
    else highlight(event.shiftKey ? -1 : 1);
  };
  prev.onclick = () => highlight(-1);
  next.onclick = () => highlight(1);

  pane.addEventListener("wheel", event => {
    if (event.ctrlKey || !event.deltaY) return;
    event.preventDefault();
    const box = pane.getBoundingClientRect();
    scale(zoom - Math.sign(event.deltaY),
      event.clientX - box.left - pane.clientLeft, event.clientY - box.top - pane.clientTop);
  }, {passive: false});
  image.draggable = false;
  pane.onpointerdown = event => {
    if (event.pointerType === "touch" || event.button !== 0 || !zoom) return;
    pane.setPointerCapture(event.pointerId);
    drag = [event.clientX + pane.scrollLeft, event.clientY + pane.scrollTop];
  };
  pane.onpointermove = event => {
    if (!drag || !pane.hasPointerCapture(event.pointerId)) return;
    pane.scrollLeft = drag[0] - event.clientX;
    pane.scrollTop = drag[1] - event.clientY;
  };
  pane.onlostpointercapture = () => { drag = null; };
  image.onerror = () => {
    if (!dialog.open || !image.hasAttribute("src")) return;
    if (window.splanCompare?.active) {
      window.splanCompare.fail();
      return;
    }
    clearSearch();
    clearImage();
    pane.hidden = byId("zoom").hidden = byId("find-tools").hidden = save.hidden = true;
    byId("unavailable").hidden = false;
  };
  less.onclick = () => scale(zoom - 1);
  more.onclick = () => scale(zoom + 1);
  byId("fit").onclick = () => scale(0);
  select.onchange = () => { clearSearch(); show(); };
  byId("close").onclick = () => dialog.close();
  dialog.onclose = () => {
    if (!dialog.open) {
      window.splanCompare?.close();
      clearSearch();
      clearImage();
      index = [];
    }
  };
  // The comparison reuses zoom and pan. Its overlay is never assigned to
  // the original SVG download or to the normal sheet print handler.
  function display(svg, w, h, fit, focus, reuse) {
    const frame = byId("diff-focus");
    frame.toggleAttribute("hidden", !focus);
    if (!reuse) {
      if (blob) URL.revokeObjectURL(blob);
      blob = null;
      pane.hidden = byId("zoom").hidden = !svg;
      if (!svg) { image.removeAttribute("src"); return; }
      pane.classList.toggle("wide", w >= h);
      blob = makeImage(svg);
      image.src = blob;
    }
    if (fit) scale(0);
    if (!focus) return;
    const [cx,cy,width,height] = focus;
    frame.setAttribute("viewBox", "0 0 " + w + " " + h);
    for (const [k,v] of Object.entries({x:cx-width/2-2, y:cy-height/2-2, width:width+4, height:height+4})) {
      frame.firstElementChild.setAttribute(k,v);
    }
    fitBox(w, h, cx, cy, width + 6, height + 6);
  }
  byId("compare").onclick = () => {
    if (!window.splanCompare || !pages?.length || !dialog.open) return;
    clearSearch();
    clearImage();
    window.splanCompare.open(primary, select.selectedIndex, display, () => {
      show();
      byId("compare").focus();
    });
  };
  open.onclick = () => { dialog.showModal(); show(); };
  window.splanPreview = ({previews, warnings = [], sourceName, encoding, libreCAD, recoded}, name, href, reopen) => {
    window.splanCompare?.close();
    if (dialog.open) dialog.close();
    open.hidden = true;
    clearSearch();
    clearImage();
    pages = previews;
    // A code page change decodes the same project. A different file,
    // even with an identical name, must start with a fresh selection.
    const sheet = recoded ? select.selectedIndex : 0;
    if (!recoded) byId("print-range").value = "";
    primary = {pages, name:sourceName, encoding, libreCAD};
    index = [];
    if (!pages?.length || !dialog.showModal) return;
    const cad = byId("save-cad");
    cad.href = href;
    cad.download = name;
    cad.textContent = JSON.parse(byId("convert").dataset.messages).download + " " + name.slice(-3).toUpperCase() + " ↓";
    filename = name.slice(0, -4);
    byId("drawing-file").textContent = sourceName || filename + ".spl8";
    select.replaceChildren();
    all.checked = true;
    byId("scope").hidden = pages.length < 2;
    pages.forEach((page, i) => {
      const title = (i+1) + " / " + pages.length + (page.name ? " · " + page.name : "");
      select.add(new Option(title, String(i)));
    });
    select.selectedIndex = sheet;
    const review = byId("review");
    review.open = false;
    review.hidden = !warnings.length;
    byId("review-list").replaceChildren(...warnings.map(message => {
      const row = document.createElement("li");
      row.textContent = message;
      return row;
    }));
    open.hidden = false;
    if (reopen || document.body.dataset.viewer === "auto") open.click();
  };
})();
