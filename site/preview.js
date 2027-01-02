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
  const expand = byId("expand");
  const search = byId("find-label");
  const match = byId("match");
  const detail = byId("match-detail");
  const companions = new WeakMap();
  function detailFocus() {
    if (detail.scrollHeight > detail.clientHeight) detail.tabIndex = 0;
    else detail.removeAttribute("tabindex");
  }
  if (window.ResizeObserver) new ResizeObserver(detailFocus).observe(detail);
  function showDetail(value = "") {
    detail.hidden = !value;
    detail.title = detail.textContent = value;
    detail.scrollTop = 0;
    detailFocus();
  }
  function pairedLabel(page, position, labels) {
    if (!page.fieldPairs) return "";
    if (!companions.has(page)) {
      const pairs = new Map();
      for (const i of JSON.parse(page.fieldPairs)) {
        pairs.set(i, i + 1);
        pairs.set(i + 1, i);
      }
      companions.set(page, pairs);
    }
    const other = companions.get(page).get(position);
    return other === undefined ? "" : labels[other]?.textContent || "";
  }
  const next = byId("next-match");
  const prev = byId("prev-match");
  let primary, pages, filename, blob, marked, zoom, drag, timer;
  const all = byId("all-sheets");
  const note = byId("scope-note");
  let parsed, index, results, current;
  const lookup = window.splanSearch("find", caseChanged => {
    // Switching between partial and full labels can reuse the same index.
    if (caseChanged) index = [];
    find();
  });
  const parse = page => new DOMParser().parseFromString(page.svg, "image/svg+xml");
  const activeDoc = () => parsed ??= parse(pages[select.selectedIndex]);
  const makeImage = text => URL.createObjectURL(new Blob([text], {type: "image/svg+xml;charset=utf-8"}));

  function clearSearch() {
    clearTimeout(timer);
    timer = null;
    search.value = match.textContent = "";
    showDetail();
    prev.disabled = next.disabled = true;
    results = [];
    note.hidden = true;
  }
  // Remember a drawing point in mm, not scroll pixels. A phone can rotate
  // while the parts list is open. Only an actual sheet owns a position:
  // comparison overlays reuse the same pane and must not overwrite it.
  const views = new WeakMap();
  let displayed;
  const ratio = page => Math.min(image.clientWidth / page.width, image.clientHeight / page.height);
  function suspend() {
    // A pending search cannot fit a result once the pane is hidden.
    if (timer) find();
    if (!displayed) return;
    const k = zoom && ratio(displayed);
    if (k) {
      views.set(displayed, {zoom,
        x:(pane.scrollLeft + (pane.clientWidth - image.clientWidth) / 2) / k,
        y:(pane.scrollTop + (pane.clientHeight - image.clientHeight) / 2) / k});
    } else views.delete(displayed);
    displayed = null;
  }
  function resume(fit = false) {
    if (!blob || pane.hidden || window.splanParts?.active() || window.splanCompare?.active) return;
    displayed = pages[select.selectedIndex];
    const view = !fit && views.get(displayed);
    if (!view) return scale(0);
    setZoom(view.zoom);
    const k = ratio(displayed);
    pane.scrollLeft = left = (image.clientWidth - pane.clientWidth) / 2 + view.x * k;
    pane.scrollTop = top = (image.clientHeight - pane.clientHeight) / 2 + view.y * k;
  }
  window.splanViewport = {suspend, resume};
  function setExpanded(on, keepPosition = true) {
    if (on === dialog.classList.contains("expanded")) return;
    if (keepPosition) suspend();
    dialog.classList.toggle("expanded", on);
    const label = on ? expand.dataset.close : expand.dataset.open;
    expand.setAttribute("aria-label", label);
    expand.setAttribute("aria-pressed", String(on));
    expand.title = label + " (F)";
    if (!keepPosition) return;
    dialog.scrollTop = 0;
    resume();
    expand.focus({preventScroll:true});
  }
  expand.onclick = () => setExpanded(!dialog.classList.contains("expanded"));
  dialog.addEventListener("cancel", event => {
    if (event.defaultPrevented || !dialog.classList.contains("expanded")) return;
    event.preventDefault();
    setExpanded(false);
  });

  function clearImage() {
    suspend();
    setExpanded(false, false);
    window.splanPrintSheet?.();
    window.splanRuler?.();
    window.splanFrame?.();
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
  function setZoom(level) {
    zoom = Math.min(5, Math.max(0, level));
    pane.dataset.zoom = String(zoom);
    less.disabled = !zoom;
    more.disabled = zoom === 5;
  }
  function scale(level, x = pane.clientWidth / 2, y = pane.clientHeight / 2) {
    const before = image.getBoundingClientRect();
    const cx = (precise(left, pane.scrollLeft) + x) / (before.width || 1);
    const cy = (precise(top, pane.scrollTop) + y) / (before.height || 1);
    setZoom(level);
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
  function show(fit = false) {
    clearImage();
    const i = select.selectedIndex;
    const page = pages[i];
    // The Excel page starts with sheet metadata, without an SVG or a DXF.
    if (page.svg === undefined && window.splanParts?.active()) {
      window.splanPrintSheet(pages, i);
      return;
    }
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
    window.splanPrintSheet?.(pages, i);
    if (!available) return;
    blob = makeImage(page.svg);
    image.src = blob;
    if (!page.images) {
      save.href = blob;
      save.download = filename + (pages.length > 1 ? "_" + String(i+1).padStart(3, "0") : "") + ".svg";
    }
    resume(fit);
    window.splanRuler?.(page, activeDoc);
    window.splanFrame?.(page, activeDoc, i, fitBox);
  }

  // Search visible text only. Reuse the parsed sheet until the dialog closes.
  // Position a temporary rectangle in the same local coordinates as FIT text.
  function highlight(step, focus = true) {
    if (marked) {
      URL.revokeObjectURL(marked);
      marked = null;
    }
    if (!results.length) {
      showDetail();
      match.textContent = search.value.trim() ? match.dataset.empty : "";
      if (blob) image.src = blob;
      return;
    }
    current = (current + step + results.length) % results.length;
    match.textContent = (current + 1) + " / " + results.length;
    const [pageIndex, labelIndex, reference] = results[current];
    if (reference !== undefined) search.value = reference;
    if (pageIndex !== select.selectedIndex) {
      select.selectedIndex = pageIndex;
      show(true);
    }
    const labels = activeDoc().getElementsByTagName("text");
    const text = labels[labelIndex];
    showDetail(pairedLabel(pages[pageIndex], labelIndex, labels));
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
    if (!focus) return;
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
  // A click in the parts list supplies an exact sheet-local TEXT ordinal.
  // If the preview cannot confirm it, leave the full sheet visible.
  window.splanLocate = (sheet, position, entries) => {
    if (sheet !== select.selectedIndex || !pages[sheet]?.svg || !blob) return;
    const labels = activeDoc().getElementsByTagName("text");
    // A repeated reference can also occur as a caption or a value. Only
    // navigate the component fields supplied by the parts list.
    // Keep each original spelling, even for duplicates such as R1 and r1.
    const confirmed = entries.filter(([i, ref]) => labels[i]?.textContent === ref);
    const selected = confirmed.findIndex(([i]) => i === position);
    if (selected < 0) return;
    clearSearch();
    all.checked = false;
    results = confirmed.map(([i, ref]) => [sheet, i, ref]);
    current = selected;
    prev.disabled = next.disabled = results.length < 2;
    highlight(0);
  };
  function find() {
    clearTimeout(timer);
    timer = null;
    const needle = lookup.key(search.value.trim());
    results = [];
    let missing = 0;
    if (needle) pages.forEach((page, i) => {
      if (!all.checked && i !== select.selectedIndex) return;
      if (!page.svg) { missing++; return; }
      // Retain just the normalized strings, never a document tree per sheet.
      if (!index[i]) {
        const doc = i === select.selectedIndex ? activeDoc() : parse(page);
        index[i] = Array.from(doc.getElementsByTagName("text"), el => lookup.key(el.textContent));
      }
      index[i].forEach((label, j) => {
        if (lookup.matches(label, needle)) results.push([i,j]);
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
    if (event.isComposing || event.defaultPrevented || event.altKey || dialog.classList.contains("listing") || window.splanCompare?.active) return;
    if ((event.ctrlKey || event.metaKey) && (event.code === "KeyF" || event.key.toLowerCase() === "f") && !byId("find-tools").hidden) {
      event.preventDefault();
      setExpanded(false);
      search.focus();
      search.select();
      return;
    }
    // Leave native shortcuts, form editing and the sheet list alone.
    if (event.ctrlKey || event.metaKey || pane.hidden ||
        event.target.closest("input, select, textarea, [contenteditable]")) return;
    if (event.code === "KeyF" && !event.shiftKey) {
      if (!event.repeat) expand.click();
    } else if (event.key === "+" || event.key === "=") more.click();
    else if (event.key === "-") less.click();
    else if (event.key === "0") scale(0);
    else return;
    event.preventDefault();
  });
  search.oninput = () => { clearTimeout(timer); timer = setTimeout(find, 180); };
  search.onkeydown = event => {
    if (event.key !== "Enter") return;
    event.preventDefault();
    navigate(event.shiftKey ? -1 : 1);
  };
  function navigate(step) {
    // A click before the debounce expires must use the new query.
    if (timer) find();
    else highlight(step);
  }
  prev.onclick = () => navigate(-1);
  next.onclick = () => navigate(1);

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
  select.onchange = event => { clearSearch(); show(event.detail?.fit); };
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
    clearImage();
    window.splanCompare.open(primary, select.selectedIndex, display, () => {
      show();
      // Repaint the original match without undoing a manual zoom or pan.
      if (results.length) highlight(0, false);
      byId("compare").focus();
    });
  };
  open.onclick = () => { dialog.showModal(); show(); };
  function installDrawing(output, name, href) {
    pages = primary.pages = output.previews;
    const cad = byId("save-cad");
    cad.href = href;
    cad.download = name;
    cad.textContent = pages.length > 1 ? cad.dataset.all + " ↓" : JSON.parse(byId("convert").dataset.messages).download + " " + name.slice(-3).toUpperCase() + " ↓";
    const warnings = output.warnings || [];
    primary.warnings = warnings;
    byId("review").hidden = !warnings.length;
    byId("review-list").replaceChildren(...warnings.map(message => {
      const row = document.createElement("li");
      row.textContent = message;
      return row;
    }));
  }
  window.splanPreview = (output, name, href, reopen, publish) => {
    const {previews, sheetInfo, sourceName, encoding, libreCAD, recoded} = output;
    window.splanCompare?.close();
    if (dialog.open) dialog.close();
    open.hidden = true;
    clearSearch();
    clearImage();
    pages = sheetInfo || previews;
    // A code page change decodes the same project. A different file,
    // even with an identical name, must start with a fresh selection.
    if (!recoded) lookup.reset();
    const sheet = recoded ? select.selectedIndex : 0;
    if (!recoded) byId("print-range").value = pages?.length > 1 && byId("parts-example") ? "*" : "";
    primary = {pages, name:sourceName, encoding, libreCAD};
    index = [];
    if (!pages?.length || !dialog.showModal) return;
    const cad = byId("save-cad");
    filename = cad.dataset.base = sourceName.slice(0, -5) || "sPlan";
    byId("review").open = false;
    if (sheetInfo) {
      cad.removeAttribute("href");
      cad.removeAttribute("download");
      cad.textContent = "";
      byId("review").hidden = true;
      byId("review-list").replaceChildren();
      window.splanParts.start(recoded, output, result => {
        const link = publish(result);
        installDrawing(result, link.download, link.href);
        return pages;
      });
    } else {
      installDrawing(output, name, href);
      window.splanParts?.start(recoded);
    }
    const caption = byId("drawing-file");
    caption.title = caption.textContent = sourceName || filename + ".spl8";
    select.replaceChildren();
    all.checked = true;
    byId("scope").hidden = pages.length < 2;
    pages.forEach((page, i) => {
      const title = (i+1) + " / " + pages.length + (page.name ? " · " + page.name : "");
      select.add(new Option(title, String(i)));
    });
    select.selectedIndex = sheet >= 0 && sheet < pages.length ? sheet : 0;
    select.parentElement.hidden = pages.length === 1 && !pages[0].name;
    open.hidden = false;
    if (reopen || document.body.dataset.viewer === "auto") open.click();
  };
})();
