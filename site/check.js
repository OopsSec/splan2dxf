(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const box = byId("inspect"), input = byId("dxf-input"), status = byId("dxf-status");
  const results = byId("dxf-results"), labels = JSON.parse(box.dataset.labels);
  const units = {1:"in", 2:"ft", 4:"mm", 5:"cm", 6:"m", 7:"km"};
  const choose = byId("choose-dxf"), secondary = byId("second-dxf");
  const comparison = byId("dxf-comparison"), prompt = choose.textContent;
  let generation = 0, worker, timer, original;

  function show(file, stats, compare) {
    // Retain only the original counts and display name, never the drawing.
    if (!compare) original = {name:file.name, stats};
    choose.textContent = compare ? choose.dataset.new : prompt;
    status.textContent = compare ? original.name + " → " + file.name : file.name;
    const format = (key, n) => key !== "units" ? n : units[n] || (n ? "#" + n : labels.unknown);
    let differences = false;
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
  async function start(file, compare = false) {
    stop();
    const id = ++generation;
    if (!compare) {
      original = null;
      choose.textContent = prompt;
    }
    results.hidden = true;
    byId("copy-note").textContent = "";
    status.textContent = labels.busy;
    status.removeAttribute("data-error");
    function fail(key) {
      if (id !== generation) return;
      stop();
      // A failed second read must not leave the previous comparison on screen.
      if (compare) show(original, original.stats, false);
      status.textContent = (compare ? original.name + " → " : "") + labels[key];
      status.dataset.error = "true";
    }
    if (file && !/\.dxf$/i.test(file.name)) return fail("extension");
    try {
      if (!file) {
        const response = await fetch(box.dataset.demo, {signal:AbortSignal.timeout?.(15000)});
        if (!response.ok) return fail("failed");
        file = new File([await response.blob()], "demo.dxf");
        if (id !== generation) return;
      }
      worker = new Worker(box.dataset.worker, {type:"module"});
      timer = setTimeout(() => fail("failed"), 15000);
      worker.onerror = () => fail("failed");
      worker.onmessage = ({data:{stats, error}}) => {
        if (id !== generation) return;
        if (error) return fail(error);
        stop();
        show(file, stats, compare);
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
    const summary = "splan2dxf DXF · " + Array.from(results.querySelectorAll("[data-field]"),
      cell => cell.dataset.field + "=" + cell.textContent).join(" · ");
    let note = summary;
    try {
      await navigator.clipboard.writeText(summary);
      note = byId("copy-dxf").dataset.copied;
    } catch { /* Leave the summary selectable when clipboard access is unavailable. */ }
    if (id === generation) byId("copy-note").textContent = note;
  };
  choose.onclick = () => input.click();
  byId("compare-dxf").onclick = () => secondary.click();
  secondary.onchange = () => {
    const file = secondary.files[0];
    secondary.value = "";
    if (file && original) start(file, true);
  };
  byId("try-dxf").onclick = () => start();
  byId("dxf-actions").hidden = false;
})();
