(() => {
  "use strict";
  const local = window.splanDXFOffline;
  const byId = id => document.getElementById(id);
  const box = byId("inspect"), input = byId("dxf-input"), status = byId("dxf-status");
  const results = byId("dxf-results"), labels = JSON.parse(box.dataset.labels);
  const units = {1:"in", 2:"ft", 4:"mm", 5:"cm", 6:"m", 7:"km"};
  const choose = byId("choose-dxf"), secondary = byId("second-dxf");
  const compareButton = byId("compare-dxf"), details = byId("dxf-types");
  const comparison = byId("dxf-comparison"), prompt = choose.textContent;
  const samples = byId("dxf-samples"), reference = byId("dxf-reference");
  let generation = 0, worker, timer, original, queuedCopy, coverage;

  function showReference(sample, stats) {
    for (const button of samples.children) button.setAttribute("aria-pressed", String(button === sample));
    reference.hidden = !sample;
    reference.replaceChildren();
    delete reference.dataset.sample;
    delete reference.dataset.match;
    if (!sample) return;
    // The inventory counts entities. It cannot measure a drawing or check its scale.
    const data = sample.dataset;
    const countsMatch = ["model", "text", "groups"].every(key => stats[key] === Number(data[key]));
    const match = countsMatch && stats.units === 4; // Both examples declare millimetres in $INSUNITS.
    reference.dataset.sample = data.sample;
    reference.dataset.match = String(match);
    const verdict = document.createElement("strong"), manual = document.createElement("div");
    verdict.textContent = match ? samples.dataset.ok :
      countsMatch ? samples.dataset.unitMismatch : samples.dataset.mismatch;
    manual.textContent = data.manual;
    reference.append(verdict, " ", data.expected, manual);
    const download = document.createElement("a");
    download.href = box.dataset[data.sample];
    download.download = data.sample + ".dxf";
    download.textContent = download.download + " ↓";
    reference.append(download);
  }

  const content = byId("dxf-content");
  function showContent(delta) {
    coverage = [];
    content.replaceChildren();
    content.hidden = !delta;
    delete content.dataset.changes;
    delete content.dataset.ambiguous;
    if (!delta) return;
    const words = labels.content;
    function add(tag, text, parent = content) {
      const node = document.createElement(tag);
      node.textContent = text;
      parent.append(node);
      return node;
    }
    content.dataset.changes = String(delta.changes);
    content.dataset.ambiguous = String(delta.ambiguous);
    if (delta.limited || delta.incompatible) {
      coverage.push("content=skipped");
      add("strong", delta.limited ? words.limit : words.units);
      return;
    }
    const {changes, items, paired, unmatched, skipped} = delta;
    coverage.push("paired=" + paired, "changed=" + changes, "unmatched=" + unmatched.join("/"),
      "skipped=" + skipped.join("/"));
    const lang = document.documentElement.lang || "en";
    const number = new Intl.NumberFormat(lang, {maximumFractionDigits:6, useGrouping:false});
    const unit = delta.units === 4 ? words.mm : units[delta.units] || "#" + delta.units;
    const length = n => number.format(n) + "\u00a0" + unit;
    const coord = p => "(" + p.map(number.format).join(" / ") + ")";
    const arrow = (x,y) => x + " → " + y;
    add("strong", words.pairs + " " + paired + " · " + words.changes + " " + changes);
    if (changes > items.length) add("div", words.first);
    for (const {before, after, moved, focus} of items) {
      const line = add("div", "");
      line.className = "dxf-edit";
      const a = before.props, b = after.props;
      const dot = before.layer === "SP_DOT", fill = before.layer === "SP_FILL";
      const title = dot ? words.junction : fill ? words.fill : "";
      const main = add("div", title ? title + " · HATCH" : before.kind, line);
      if (before.kind === "TEXT") {
        // Distinguish scripts and whitespace even if two glyphs look identical.
        const quoted = s => "«" + s + "»";
        main.append(" · ");
        add("bdi", quoted(a[0]), main);
        if (a[0] !== b[0]) {
          main.append(" → ");
          add("bdi", quoted(b[0]), main);
          const u = s => s ? "U+" + s.codePointAt(0).toString(16).toUpperCase().padStart(4,"0") : "∅";
          const x = Array.from(a[0]), y = Array.from(b[0]);
          let i = 0;
          while (x[i] === y[i]) i++;
          add("small", words.char + " " + (i+1) + " · " + arrow(u(x[i]), u(y[i])), line);
        }
        if (a[1] !== b[1]) add("div", words.height + " " + arrow(length(a[1]), length(b[1])), line);
        if (a[2] !== b[2]) add("div", words.angle + " " + arrow(number.format(a[2])+"°", number.format(b[2])+"°"), line);
        if (a[3] !== b[3] || a[4] !== b[4]) add("div", words.align, line);
      } else if ((dot || before.kind === "CIRCLE") && a[0] !== b[0]) {
        add("div", words.radius + " " + arrow(length(a[0]), length(b[0])), line);
      }
      if (moved) add("div", (dot ? words.centreShift : words.moved) + " " + length(moved), line);
      if (fill || before.kind === "SOLID" || before.kind === "LWPOLYLINE") {
        const path = row => row.props[0] ? words.closedPath : words.openPath;
        if (before.kind === "LWPOLYLINE") main.append(" · " + (a[0] === b[0] ?
          path(before) : arrow(path(before), path(after))));
        const n = before.points.length, m = after.points.length;
        add("div", words.vertices + " " + (n === m ? n : arrow(n,m)), line);
        // A topology edit does not have a one-to-one displacement.
        const [p,q] = focus || [before.points[0], after.points[0]];
        add("small", "XY · " + arrow(coord(p), coord(q)) + " " + unit, line);
        continue;
      }
      const at = row => row.points.map(coord).join(" — ");
      add("small", "XY · " + (moved ? arrow(at(before), at(after)) : at(before)) + " " + unit, line);
    }
    if (unmatched.some(Boolean)) add("div", words.unmatched + " " + arrow(...unmatched));
    add("div", words.skipped + " " + arrow(...skipped));
    add("small", words.scope);
  }

  function show(file, stats, types, compare, sample, snapshot, delta) {
    showContent(delta);
    // Keep a bounded projection in memory only until the next original.
    if (!compare) original = {name:file.name, stats, types, sample, snapshot};
    showReference(original.sample, original.stats);
    compareButton.hidden = false;
    choose.classList.remove("primary");
    choose.textContent = choose.dataset.new;
    status.textContent = compare ? original.name + " → " + file.name : file.name;
    const format = (key, n) => key !== "units" ? n : units[n] || (n ? "#" + n : labels.unknown);
    details.replaceChildren();
    if (compare) {
      // Include types that disappeared entirely, as well as newly added types.
      const names = new Set([...Object.keys(original.types), ...Object.keys(types)]);
      // The TEXT + MTEXT card already covers changes in plain text alone.
      if (!original.types.MTEXT && !types.MTEXT) names.delete("TEXT");
      for (const name of [...names].sort()) {
        const before = original.types[name] || 0, after = types[name] || 0;
        if (before === after) continue;
        const item = document.createElement("li");
        item.textContent = name + " " + before + " → " + after;
        details.append(item);
      }
    }
    details.hidden = !details.childElementCount;
    let differences = !details.hidden || delta?.changes || delta?.unmatched?.some(Boolean);
    for (const cell of results.querySelectorAll("[data-field]")) {
      const key = cell.dataset.field, old = original.stats[key], value = stats[key];
      // Missing and zero INSUNITS both display as unspecified.
      const changed = compare && format(key, old) !== format(key, value);
      cell.textContent = (changed ? format(key, old) + " → " : "") + format(key, value);
      cell.parentNode.classList.toggle("changed", changed);
      differences ||= changed;
    }
    comparison.hidden = !compare;
    comparison.textContent = !compare ? "" : differences ? comparison.dataset.changed : comparison.dataset.same;
    byId("no-labels").hidden = stats.text > 0;
    byId("has-blocks").hidden = stats.inserts === 0;
    byId("has-images").hidden = stats.images === 0;
    byId("has-masks").hidden = stats.masks === 0;
    byId("check-unit").hidden = stats.units === 4;
    results.hidden = false;
  }

  function stop() {
    clearTimeout(timer);
    worker?.terminate();
    worker = null;
  }
  async function start(file, compare = false, copy, sample) {
    stop();
    const id = ++generation;
    queuedCopy = copy;
    if (!compare) {
      original = null;
      showReference(null);
      compareButton.hidden = true;
      choose.classList.add("primary");
      choose.textContent = prompt;
    }
    showContent();
    results.hidden = true;
    byId("copy-note").textContent = "";
    status.textContent = labels.busy;
    status.removeAttribute("data-error");
    function fail(key) {
      if (id !== generation) return;
      stop();
      queuedCopy = null;
      // A failed second read must not leave the previous comparison on screen.
      if (compare) {
        show(original, original.stats, original.types, false, original.sample, original.snapshot);
        status.textContent = file.name + " — " + labels[key] + " " + labels.showing + " " + original.name;
      } else status.textContent = labels[key];
      status.dataset.error = "true";
    }
    if (file && !/\.dxf$/i.test(file.name)) return fail("extension");
    try {
      if (!file) {
        if (local) return fail("failed");
        const name = sample.dataset.sample;
        const response = await fetch(box.dataset[name], {signal:AbortSignal.timeout?.(15000)});
        if (!response.ok) return fail("failed");
        file = new File([await response.blob()], name + ".dxf");
        if (id !== generation) return;
      }
      worker = local ? new Worker(local.worker) : new Worker(box.dataset.worker, {type:"module"});
      timer = setTimeout(() => fail("failed"), 15000);
      worker.onerror = () => fail("failed");
      worker.onmessage = ({data:{stats, types, snapshot, delta, error}}) => {
        if (id !== generation) return;
        if (error) return fail(error);
        stop();
        show(file, stats, types, compare, sample, snapshot, delta);
        // Only read a dropped second file once the first has passed inspection.
        if (queuedCopy) start(queuedCopy, true);
      };
      worker.postMessage({file, baseline:compare ? original.snapshot : null});
    } catch { fail("failed"); }
  }
  input.addEventListener("change", () => {
    const file = input.files[0];
    input.value = "";
    if (!file) return;
    if (!local && fromHash()) history.replaceState(history.state, "", "#inspect");
    start(file);
  });
  byId("copy-dxf").onclick = async () => {
    // Copy only the fixed field names and counts, never paths, layer names or labels.
    const id = generation;
    const counts = Array.from(results.querySelectorAll("[data-field]"),
      cell => cell.dataset.field + "=" + cell.textContent);
    for (const item of details.children) counts.push(item.textContent);
    counts.push(...coverage);
    const summary = "splan2dxf DXF · " + counts.join(" · ");
    let note = summary;
    try {
      await navigator.clipboard.writeText(summary);
      note = byId("copy-dxf").dataset.copied;
    } catch { /* Leave the summary selectable when clipboard access is unavailable. */ }
    if (id === generation) byId("copy-note").textContent = note;
  };
  choose.onclick = () => input.click();
  compareButton.onclick = () => secondary.click();
  secondary.onchange = () => {
    const file = secondary.files[0];
    secondary.value = "";
    if (file && original) start(file, true);
  };
  local?.onDrop((file, copy) => {
    // A second drop can arrive while the worker is still reading the original.
    if (!copy && worker && !original) queuedCopy = file;
    else start(file, !!original && !copy, copy);
  });
  function fromHash() {
    // The fragment only selects a fixed button. Never use it as a URL or selector.
    return Array.from(samples.children).find(button => location.hash === "#" + button.dataset.sample);
  }
  byId("dxf-actions").hidden = false;
  for (const button of samples.children) {
    const name = button.dataset.sample;
    // One download URL per bundled example. User files never get a URL.
    if (local?.[name]) box.dataset[name] = URL.createObjectURL(local[name]);
    button.onclick = () => {
      if (!local) history.replaceState(history.state, "", "#" + name);
      start(local?.[name], false, null, button);
    };
  }
  function openExample() {
    const button = fromHash();
    if (!button) return;
    box.scrollIntoView({block:"start"});
    start(null, false, null, button);
  }
  if (local) return;
  window.addEventListener("hashchange", openExample);
  openExample();
})();
