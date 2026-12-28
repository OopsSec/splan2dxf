(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const box = byId("inspect"), input = byId("dxf-input"), status = byId("dxf-status");
  const results = byId("dxf-results"), labels = JSON.parse(box.dataset.labels);
  const units = {1:"in", 2:"ft", 4:"mm", 5:"cm", 6:"m", 7:"km"};
  let generation = 0, worker, timer;
  function stop() {
    clearTimeout(timer);
    worker?.terminate();
    worker = null;
  }
  async function start(file) {
    stop();
    const id = ++generation;
    results.hidden = true;
    byId("copy-note").textContent = "";
    status.textContent = labels.busy;
    status.removeAttribute("data-error");
    function fail(key) {
      if (id !== generation) return;
      stop();
      status.textContent = labels[key];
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
        status.textContent = file.name;
        for (const cell of results.querySelectorAll("[data-field]")) {
          const field = cell.dataset.field, value = stats[field];
          cell.textContent = field !== "units" ? value : units[value] || (value ? "#" + value : labels.unknown);
        }
        byId("no-labels").hidden = stats.text > 0;
        byId("has-blocks").hidden = stats.inserts === 0;
        byId("has-images").hidden = stats.images === 0;
        byId("check-unit").hidden = stats.units === 4;
        results.hidden = false;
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
  byId("choose-dxf").onclick = () => input.click();
  byId("try-dxf").onclick = () => start();
  byId("dxf-actions").hidden = false;
})();
