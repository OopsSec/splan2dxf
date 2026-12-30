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
  const body = byId("count-body");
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
  const perPage = 40;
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
  toggle.onclick = () => {
    setMode(!active());
    range.dispatchEvent(new Event("input", {bubbles:true}));
  };
  function openSheet(index) {
    const sheet = byId("sheet");
    setMode(false);
    sheet.selectedIndex = index;
    sheet.dispatchEvent(new Event("change", {bubbles:true}));
    toggle.focus({preventScroll:true});
  }

  function paint() {
    body.replaceChildren();
    for (const [number, , value, count, refs, ...warnings] of matches.slice(offset, offset + perPage)) {
      const review = warnings.join(" · ");
      const tr = document.createElement("tr");
      const link = document.createElement("button");
      const index = Number(number) - 1;
      link.type = "button";
      link.textContent = number;
      link.title = body.dataset.open + " " + number + " " + (pages[index].name || "");
      link.setAttribute("aria-label", link.title);
      link.onclick = () => openSheet(index);
      tr.insertCell().append(link);
      tr.insertCell().textContent = refs || "—";
      tr.insertCell().textContent = value || "—";
      tr.insertCell().textContent = count || "—";
      tr.insertCell().textContent = review;
      if (review) tr.className = "check";
      body.append(tr);
    }
    byId("count-scroll").hidden = !matches.length;
    byId("count-scroll").scrollTop = 0;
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
    const q = search.value.trim().normalize("NFC").toLowerCase();
    reset.hidden = byId("count-filter-note").hidden = !q && !flag.checked;
    const selected = reason.value;
    matches = rows.filter(row => (!flag.checked || row[5]) && (!selected || row[5] === selected) &&
      (!q || [row[4], row[2]].some(s => s.normalize("NFC").toLowerCase().includes(q))));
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
    controller?.abort();
    controller = book = pages = null;
    rows = matches = [];
    retry.hidden = view.hidden = true;
    retry.onclick = choose.onclick = apply.onclick = null;
    body.replaceChildren();
    list.replaceChildren();
    if (picker.open) picker.close();
    message.textContent = "";
  }
  async function load(selected) {
    const job = controller = new AbortController();
    try {
      const result = await window.splanSubset(selected, "listing", document.createElement("span"), job);
      if (controller !== job || !dialog.open || !active()) return;
      message.textContent = "";
      if (result.cellLimit) { message.textContent = xlsx.dataset.cell; return; }
      if (result.partsLimit) { message.textContent = xlsx.dataset.limit; return; }
      if (result.rows === 0) {
        csv.disabled = true;
        message.textContent = byId("export-status").dataset.empty;
        return;
      }
      if (result.ext !== "xlsx" || !result.data?.byteLength || result.sheets !== selected.length) {
        message.textContent = result.error || copy.failed;
        retry.hidden = false;
        return;
      }
      rows = JSON.parse(result.counts);
      delete result.counts;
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
    start(recoded) {
      lastSelection = null;
      search.value = "";
      flag.checked = false;
      toggle.hidden = !window.splanSubset;
      setMode(!toggle.hidden && (recoded ? active() : Boolean(byId("parts-example"))));
    },
    update(sheets, selected, current) {
      clear();
      pages = sheets;
      setupChooser(selected, current);
      if (!active() || !selected) return;
      xlsx.disabled = true;
      message.textContent = message.dataset.wait;
      retry.onclick = () => range.dispatchEvent(new Event("input", {bubbles:true}));
      timer = setTimeout(() => load(selected), 140);
    },
    printing() {
      if (!active()) return false;
      if (book) message.textContent = message.dataset.print;
      return true;
    }
  };
})();
