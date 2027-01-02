// Both exports and the drawing use print-range as the source of sheet order.
"use strict";
(() => {
  const byId = id => document.getElementById(id);
  const dialog = byId("drawing");
  const toggle = byId("parts-toggle");
  if (!dialog || !toggle) return;
  const label = byId("drawing-label");
  const original = label.textContent;
  const panel = byId("parts-panel");
  const range = byId("print-range");
  const choose = byId("pick-sheets");
  const picker = byId("sheet-selector");
  const list = byId("pick-list");
  const apply = byId("pick-apply");
  const xlsx = byId("save-xlsx");
  const csv = byId("save-parts");
  const message = byId("count-message");
  const retry = byId("count-retry");
  const findDrawing = byId("count-search-drawing");
  const allSheets = byId("count-all-sheets");
  const body = byId("count-body");
  const scroll = byId("count-scroll");
  const search = byId("count-find");
  const flag = byId("count-flag");
  const reason = byId("count-reason");
  const reasonNote = byId("count-reason-note");
  const reset = byId("count-reset");
  const view = byId("count-view");
  const prev = byId("count-prev");
  const next = byId("count-next");
  const copy = JSON.parse(byId("convert").dataset.messages);
  const active = () => dialog.classList.contains("listing");
  const progress = byId("drawing-progress");
  const phase = byId("drawing-phase");
  const cancel = byId("drawing-cancel");
  const drawingError = byId("drawing-error");
  const sheet = byId("sheet");
  const perPage = 40;
  let firstList, attach, drawingJob;
  let returnTo;
  const references = new WeakMap();
  let lastSelection, draft, controller, timer, filterTimer, book, pages, rows = [], matches = [], offset = 0;

  // Only Apply edits the range. Preserve a descending range and the order
  // of each click. A blank input follows the current drawing sheet.
  function redraw() {
    const count = byId("pick-count");
    count.textContent = draft.length ? count.dataset.label + " " + draft.length : count.dataset.none;
    apply.disabled = !draft.length;
    Array.from(list.children).forEach((row, index) => {
      const n = draft.indexOf(index);
      row.firstElementChild.checked = n >= 0;
      row.lastElementChild.textContent = n >= 0 ? String(n + 1) : "";
    });
  }
  function setupChooser(selected, current) {
    choose.textContent = choose.dataset.title + (selected ? " (" + selected.length + ")" : "");
    choose.onclick = () => {
      draft = selected?.slice() || [];
      list.replaceChildren();
      pages.forEach((sheet, index) => {
        const row = document.createElement("label");
        const box = document.createElement("input");
        box.type = "checkbox";
        const name = document.createElement("span");
        name.textContent = String(index + 1) + (sheet.name ? " · " + sheet.name : "");
        const position = document.createElement("b");
        position.setAttribute("aria-hidden", "true");
        row.append(box, name, position);
        box.onchange = () => {
          if (box.checked) draft.push(index);
          else draft = draft.filter(n => n !== index);
          redraw();
        };
        list.append(row);
      });
      byId("pick-current").onclick = () => { draft = [current]; redraw(); };
      redraw();
      picker.showModal();
      list.scrollTop = 0;
    };
    apply.onclick = () => {
      if (!draft.length) return;
      const all = draft.length === pages.length && draft.every((n, i) => n === i);
      range.value = all ? "*" : draft.map(n => n + 1).join(",");
      picker.close();
      range.dispatchEvent(new Event("input", {bubbles:true}));
    };
  }
  allSheets.onclick = () => {
    range.value = "*";
    range.dispatchEvent(new Event("input", {bubbles:true}));
    choose.focus();
  };
  choose.dataset.title = choose.textContent;
  byId("pick-none").onclick = () => { draft = []; redraw(); };
  byId("pick-all").onclick = () => { draft = pages.map((_, i) => i); redraw(); };
  byId("pick-cancel").onclick = () => picker.close();

  function setMode(on) {
    dialog.classList.toggle("listing", on);
    panel.hidden = !on;
    label.textContent = on ? toggle.dataset.title : original;
    toggle.textContent = on ? toggle.dataset.back : toggle.dataset.open;
    dialog.scrollTop = 0;
  }
  cancel.textContent = copy.cancel;
  cancel.onclick = () => drawingJob?.abort();
  progress.oncancel = event => { event.preventDefault(); cancel.click(); };
  // Keep the table usable after a cancelled or failed DXF conversion. Only
  // the current file can attach a new download and replace its sheet metadata.
  async function buildDrawing() {
    if (drawingJob || !dialog.open) return false;
    const job = drawingJob = new AbortController();
    drawingError.hidden = true;
    phase.textContent = copy.loading;
    progress.showModal();
    try {
      const result = await window.splanSubset(undefined, undefined, phase, job);
      if (drawingJob !== job || !dialog.open) return false;
      // A timeout also aborts the worker, but must show its error.
      if (result.error) throw new Error(result.error);
      if (job.signal.aborted || result.cancelled) return false;
      if (result.previews?.length !== pages.length) throw new Error(copy.failed);
      pages = attach(result);
      attach = null;
      return true;
    } catch (err) {
      if (drawingJob === job && dialog.open) {
        drawingError.textContent = err.message || copy.failed;
        drawingError.hidden = false;
      }
      return false;
    } finally {
      if (drawingJob === job) {
        drawingJob = null;
        progress.close();
        if (!drawingError.hidden) drawingError.focus();
      }
    }
  }
  toggle.onclick = async () => {
    if (attach) {
      if (!await buildDrawing()) return;
      setMode(false);
      sheet.dispatchEvent(new Event("change", {bubbles:true}));
      return;
    }
    const listing = !active();
    if (listing) window.splanViewport.suspend();
    setMode(listing);
    if (!listing) window.splanViewport.resume();
    range.dispatchEvent(new Event("input", {bubbles:true}));
  };
  // Positions identify fields in this file, even when the same reference is
  // repeated or an embedded part is drawn before its parent.
  function referenceIndex(page, position) {
    if (!position || !page?.svg || !page.references) return;
    if (!references.has(page)) references.set(page, JSON.parse(page.references));
    const index = references.get(page)[position];
    if (Number.isInteger(index) && index >= 0) return index;
  }
  async function openSheet(index, button, ref, position, group) {
    const row = button.closest("tr");
    const origin = row && {row:row.sectionRowIndex, id:row.dataset.id, column:button.parentElement.cellIndex,
                    part:button.dataset.part, tableTop:scroll.scrollTop, dialogTop:dialog.scrollTop};
    if (attach && !await buildDrawing()) return;
    const target = referenceIndex(pages[index], position);
    // Capture duplicates before the sheet change clears the table. Preserve
    // list order even when the SVG draws a nested part before its parent.
    const repeats = group && target !== undefined ? rows
      .filter(r => r.target?.group === group && Number(r[0]) === index + 1)
      .map(r => [referenceIndex(pages[index], r.target.positions[0]), r[4]])
      .filter(([i]) => Number.isInteger(i)) : [[target, ref]];
    returnTo = origin;
    setMode(false);
    sheet.selectedIndex = index;
    // A sheet link requests the whole drawing, even on a previous visit.
    sheet.dispatchEvent(new CustomEvent("change", {bubbles:true, detail:{fit:true}}));
    if (target !== undefined) window.splanLocate?.(index, target, repeats);
    if (button === findDrawing && !byId("find-tools").hidden) byId("find-label").focus();
    else toggle.focus({preventScroll:true});
  }
  dialog.addEventListener("close", () => { returnTo = null; });

  const groupSize = 12;
  const groupStarts = new Map();
  const lookup = window.splanSearch("count", () => filter());
  let appliedQuery = "";
  // A single nonstandard label may itself contain a comma and a space.
  function referencesOf(row) {
    return Number(row[3]) > 1 ? row[4].split(", ") : [row[4]];
  }
  function hit(text) {
    return appliedQuery !== "" && lookup.matches(lookup.key(text), appliedQuery);
  }
  function drawReferences(field, row, index, sheetTitle, suffix) {
    const names = referencesOf(row);
    const positions = row.target?.positions;
    if (positions?.length !== names.length) {
      field.textContent = row[4] || "—";
      return;
    }
    const many = names.length > 1;
    field.classList.toggle("ref-group", many);
    let start = groupStarts.get(row.id);
    if (start === undefined) {
      start = 0;
      const query = appliedQuery;
      if (query && names.length > groupSize) {
        const keys = names.map(lookup.key);
        const exact = keys.indexOf(query);
        const first = exact >= 0 ? exact : keys.findIndex(name => lookup.matches(name, query));
        if (first > 0) start = Math.floor(first / groupSize) * groupSize;
      }
    }
    // Bound the number of interactive elements even for thousands of parts.
    function show(focus) {
      field.replaceChildren();
      const end = Math.min(names.length, start + groupSize);
      for (let i = start; i < end; i++) {
        const ref = names[i];
        const position = positions[i];
        if (!position || !ref.trim() || (!attach && referenceIndex(pages[index], position) === undefined)) {
          const label = document.createElement("span");
          label.textContent = ref.trim() ? ref : "—";
          if (hit(ref)) label.className = "search-hit";
          field.append(label);
          continue;
        }
        const locate = document.createElement("button");
        locate.type = "button";
        locate.textContent = ref;
        if (hit(ref)) locate.className = "search-hit";
        locate.dataset.part = String(i);
        locate.title = body.dataset.locate + " " + ref + suffix;
        locate.setAttribute("aria-label", locate.title + " · " + sheetTitle);
        locate.onclick = () => openSheet(index, locate, ref, position, row.target.group);
        field.append(locate);
      }
      if (names.length <= groupSize) return;
      const nav = document.createElement("div");
      nav.className = "ref-nav";
      const status = document.createElement("output");
      status.textContent = (start + 1) + "–" + end + " / " + names.length;
      nav.append(status);
      for (const step of [-1, 1]) {
        const move = document.createElement("button");
        move.type = "button";
        move.textContent = step < 0 ? "←" : "→";
        move.setAttribute("aria-label", (step < 0 ? prev : next).textContent + " · " + sheetTitle);
        move.disabled = step < 0 ? start === 0 : end === names.length;
        move.onclick = () => {
          start += step * groupSize;
          groupStarts.set(row.id, start);
          show(true);
        };
        nav.append(move);
      }
      field.append(nav);
      if (focus) field.querySelector("button:enabled")?.focus();
    }
    show(false);
  }

  function paint() {
    body.replaceChildren();
    for (const row of matches.slice(offset, offset + perPage)) {
      const [number, , value, count, , ...warnings] = row;
      const suffix = row.target?.repeat ? " · " + body.dataset.repeat + " " + row.target.repeat : "";
      const review = warnings.join(" · ") + suffix;
      const tr = document.createElement("tr");
      tr.dataset.id = row.id;
      const link = document.createElement("button");
      const index = Number(number) - 1;
      link.type = "button";
      link.textContent = number;
      link.title = body.dataset.open + " " + number + " " + (pages[index].name || "");
      link.setAttribute("aria-label", link.title);
      link.onclick = () => openSheet(index, link);
      tr.insertCell().append(link);
      drawReferences(tr.insertCell(), row, index, link.title, suffix);
      const rating = tr.insertCell();
      rating.textContent = value || "—";
      if (hit(value)) rating.className = "search-hit";
      tr.insertCell().textContent = count || "—";
      tr.insertCell().textContent = review;
      if (review) tr.className = "check";
      body.append(tr);
    }
    scroll.hidden = !matches.length;
    scroll.scrollTop = 0;
    byId("count-empty").hidden = matches.length !== 0;
    byId("count-nav").hidden = matches.length <= perPage;
    prev.disabled = offset === 0;
    next.disabled = offset + perPage >= matches.length;
    byId("count-position").textContent = (offset + 1) + "–" + Math.min(matches.length, offset + perPage) + " / " + matches.length;
  }
  prev.onclick = () => { offset -= perPage; paint(); };
  next.onclick = () => { offset += perPage; paint(); };
  function filter(restore = false) {
    clearTimeout(filterTimer);
    const q = lookup.key(search.value.trim());
    // Opening a drawing can cancel a pending search before the table updates.
    if (q !== appliedQuery) {
      restore = false;
      returnTo = null;
      appliedQuery = q;
    }
    byId("count-filter-note").hidden = !q && !flag.checked;
    reset.hidden = !q && !flag.checked && !lookup.active;
    const selected = reason.value;
    matches = rows.filter(row => (!flag.checked || row[5]) && (!selected || row[5] === selected) &&
      (!q || hit(row[2]) || (lookup.exact ? referencesOf(row).some(hit) : hit(row[4]))));
    byId("count-matched").textContent = matches.length + " / " + rows.length;
    if (restore !== true) groupStarts.clear();
    if (restore !== true || offset >= matches.length) offset = 0;
    paint();
  }
  search.oninput = () => {
    clearTimeout(filterTimer);
    filterTimer = setTimeout(filter, 100);
  };
  flag.onchange = () => {
    if (!flag.checked) reason.value = "";
    filter();
  };
  reason.onchange = () => {
    if (reason.value) flag.checked = true;
    filter();
  };
  reset.onclick = () => {
    lookup.reset();
    search.value = reason.value = "";
    flag.checked = false;
    filter();
    search.focus();
  };
  dialog.addEventListener("keydown", event => {
    if (!active() || view.hidden || !(event.metaKey || event.ctrlKey) || event.code !== "KeyF") return;
    event.preventDefault();
    search.focus();
    search.select();
  });

  function clear() {
    clearTimeout(timer);
    clearTimeout(filterTimer);
    drawingJob?.abort();
    drawingJob = null;
    if (progress.open) progress.close();
    drawingError.hidden = true;
    drawingError.textContent = "";
    controller?.abort();
    controller = book = pages = null;
    rows = matches = [];
    findDrawing.hidden = allSheets.hidden = retry.hidden = view.hidden = true;
    findDrawing.onclick = retry.onclick = choose.onclick = apply.onclick = null;
    body.replaceChildren();
    list.replaceChildren();
    if (picker.open) picker.close();
    message.textContent = "";
  }
  async function load(selected, ready) {
    const job = controller = new AbortController();
    try {
      const result = ready || await window.splanSubset(selected, "listing", document.createElement("span"), job);
      if (controller !== job || !dialog.open || !active()) return;
      message.textContent = "";
      if (result.cellLimit) { message.textContent = xlsx.dataset.cell; return; }
      if (result.partsLimit) { message.textContent = xlsx.dataset.limit; return; }
      if (result.rows === 0) {
        csv.disabled = true;
        message.textContent = byId("export-status").dataset.empty;
        allSheets.hidden = selected.length === pages.length;
        findDrawing.hidden = !attach && !pages[selected[0]].svg;
        findDrawing.onclick = () => openSheet(selected[0], findDrawing);
        return;
      }
      if (result.ext !== "xlsx" || !result.data?.byteLength || result.sheets !== selected.length) {
        message.textContent = result.error || copy.failed;
        retry.hidden = false;
        return;
      }
      rows = JSON.parse(result.counts);
      const targets = result.targets ? JSON.parse(result.targets) : [];
      rows.forEach((row, i) => {
        row.id = String(i);
        row.target = targets[i];
      });
      delete result.counts;
      delete result.targets;
      // Only the primary reason in column 6 counts toward the totals.
      // Other warnings stay visible on the row, even when filtering.
      const counts = new Map();
      let unresolved = 0;
      for (const row of rows) {
        if (!row[5]) continue;
        counts.set(row[5], (counts.get(row[5]) || 0) + 1);
        unresolved++;
      }
      byId("count-total").textContent = result.rows;
      byId("count-good").textContent = result.rows - unresolved;
      byId("count-issues").textContent = unresolved;
      flag.disabled = !unresolved;
      const key = selected.join(",");
      const restore = key === lastSelection;
      if (!restore) search.value = "";
      if (!restore || !unresolved) flag.checked = false;
      const previous = reason.value;
      reason.length = 1;
      for (const [name, total] of counts) reason.add(new Option(name + " (" + total + ")", name));
      reason.hidden = !unresolved;
      reasonNote.hidden = !rows.some(row => row.length > 6);
      reason.value = restore && counts.has(previous) ? previous : "";
      lastSelection = key;
      filter(restore);
      book = result;
      view.hidden = false;
      if (restore && returnTo) {
        const {row, id, column, part, tableTop, dialogTop} = returnTo;
        // A pending filter can replace the row before the table reopens.
        const tr = body.rows[row];
        if (tr?.dataset.id === id) {
          scroll.scrollTop = tableTop;
          dialog.scrollTop = dialogTop;
          if (document.activeElement === toggle) {
            const buttons = tr.cells[column].querySelectorAll("button");
            Array.from(buttons).find(b => b.dataset.part === part)?.focus({preventScroll:true});
          }
        }
      }
      returnTo = null;
      if (!window.splanExportBusy?.()) xlsx.disabled = false;
    } catch {
      if (controller === job) {
        message.textContent = copy.failed;
        retry.hidden = false;
      }
    }
  }
  window.splanParts = {
    active, clear, workbook:() => book,
    start(recoded, initial, onDrawing) {
      if (!recoded) lookup.reset();
      firstList = initial;
      attach = onDrawing;
      returnTo = null;
      lastSelection = null;
      search.value = "";
      flag.checked = false;
      toggle.hidden = !window.splanSubset;
      setMode(!toggle.hidden && (recoded ? active() : Boolean(byId("parts-example"))));
    },
    update(sheets, selected, current) {
      clear();
      const ready = firstList;
      firstList = null;
      if (selected?.join(",") !== lastSelection) returnTo = null;
      pages = sheets;
      setupChooser(selected, current);
      if (!active() || !selected) return;
      xlsx.disabled = true;
      message.textContent = message.dataset.wait;
      retry.onclick = () => range.dispatchEvent(new Event("input", {bubbles:true}));
      // A code page change can retain a smaller or reordered selection.
      if (ready && selected.length === sheets.length && selected.every((n, i) => n === i)) {
        void load(selected, ready);
        return;
      }
      timer = setTimeout(() => load(selected), 140);
    },
    printing() {
      if (!active()) return false;
      if (book) message.textContent = message.dataset.print;
      return true;
    }
  };
})();
