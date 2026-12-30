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
  let generation = 0, worker, timer, original, queuedCopy;

  function show(file, stats, types, compare) {
    // Retain only the original counts and display name, never the drawing.
    if (!compare) original = {name:file.name, stats, types};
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
    let differences = !details.hidden;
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
  async function start(file, compare = false, copy) {
    stop();
    const id = ++generation;
    queuedCopy = copy;
    if (!compare) {
      original = null;
      compareButton.hidden = true;
      choose.classList.add("primary");
      choose.textContent = prompt;
    }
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
        show(original, original.stats, original.types, false);
        status.textContent = file.name + " — " + labels[key] + " " + labels.showing + " " + original.name;
      } else status.textContent = labels[key];
      status.dataset.error = "true";
    }
    if (file && !/\.dxf$/i.test(file.name)) return fail("extension");
    try {
      if (!file && local) file = local.demo;
      if (!file) {
        const response = await fetch(box.dataset.demo, {signal:AbortSignal.timeout?.(15000)});
        if (!response.ok) return fail("failed");
        file = new File([await response.blob()], "demo.dxf");
        if (id !== generation) return;
      }
      worker = local ? new Worker(local.worker) : new Worker(box.dataset.worker, {type:"module"});
      timer = setTimeout(() => fail("failed"), 15000);
      worker.onerror = () => fail("failed");
      worker.onmessage = ({data:{stats, types, error}}) => {
        if (id !== generation) return;
        if (error) return fail(error);
        stop();
        show(file, stats, types, compare);
        // Only read a dropped second file once the first has passed inspection.
        if (queuedCopy) start(queuedCopy, true);
      };
      worker.postMessage(file);
    } catch { fail("failed"); }
  }
  input.addEventListener("change", () => {
    const file = input.files[0];
    input.value = "";
    if (file) start(file);
  });
  byId("copy-dxf").onclick = async () => {
    // Copy only the fixed field names and counts, never paths, layer names or labels.
    const id = generation;
    const counts = Array.from(results.querySelectorAll("[data-field]"),
      cell => cell.dataset.field + "=" + cell.textContent);
    for (const item of details.children) counts.push(item.textContent);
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
  byId("try-dxf").onclick = () => start();
  byId("dxf-actions").hidden = false;
})();
