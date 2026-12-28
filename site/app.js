"use strict";
(() => {
  const base = document.currentScript.src;
  const area = document.getElementById("convert");
  const file = document.getElementById("file");
  const choose = document.getElementById("choose");
  const demo = document.getElementById("demo");
  const status = document.getElementById("status");
  const copy = JSON.parse(area.dataset.messages);
  let downloadURL;

  function message(text, error = false) {
    status.classList.toggle("error", error);
    status.textContent = text;
  }

  function showResult(output, inputName) {
    if (output.failed || output.error) {
      message(output.error || copy.failed, true);
      return;
    }
    const {ext, data, sheets, texts, objects, warnings} = output;
    const link = document.createElement("a");
    const type = ext === "zip" ? "application/zip" : "image/vnd.dxf";
    downloadURL = URL.createObjectURL(new Blob([data], {type}));
    link.href = downloadURL;
    link.download = inputName.slice(0, -5) + "." + ext;
    link.textContent = copy.download + " " + ext.toUpperCase() + " ↓";
    link.className = "primary";
    message([copy.done, copy.sheets + " " + sheets, copy.objects + " " + objects,
      copy.texts + " " + texts].join(" · "));
    status.append(document.createElement("br"), link);
    if (ext === "zip") warnings.unshift(copy.zip);
    for (const text of warnings) {
      const p = document.createElement("p");
      p.textContent = text;
      status.append(p);
    }
    link.focus();
  }

  // Use a fresh worker per drawing to release the Go heap and all file data.
  async function convert(files, sample = false) {
    if (choose.disabled) return;
    if (downloadURL) URL.revokeObjectURL(downloadURL);
    downloadURL = undefined;
    if (!sample && (files.length !== 1 || !/\.spl8$/i.test(files[0].name))) {
      return message(copy.invalid, true);
    }
    if (!sample && files[0].size > 16 * 1024 * 1024) return message(copy.size, true);
    choose.disabled = demo.disabled = true;
    message(copy.busy);
    let worker, timer;
    try {
      const lang = document.documentElement.lang === "ru" ? "ru" : "en";
      const source = sample ? await fetch(new URL("demo.spl8", base), {signal: AbortSignal.timeout(20000)}) : files[0];
      if (sample && !source.ok) throw new Error();
      const buffer = await source.arrayBuffer();
      worker = new Worker(new URL("worker.js", base));
      const result = await new Promise((resolve, reject) => {
        timer = setTimeout(() => resolve({error: copy.timeout}), 90000);
        worker.onmessage = event => resolve(event.data);
        worker.onerror = worker.onmessageerror = reject;
        worker.postMessage({buffer, lang}, [buffer]);
      });
      showResult(result, sample ? "demo.spl8" : source.name);
    } catch {
      message(copy.failed, true);
    } finally {
      clearTimeout(timer);
      worker?.terminate();
      choose.disabled = demo.disabled = false;
    }
  }

  choose.onclick = () => { file.value = ""; file.click(); };
  file.onchange = () => { if (file.files.length) convert(file.files); };
  demo.onclick = () => convert([], true);
  document.addEventListener("dragover", event => {
    if (!event.dataTransfer.types.includes("Files")) return;
    event.preventDefault();
    area.classList.add("drag");
  });
  document.addEventListener("dragleave", event => {
    if (!event.relatedTarget) area.classList.remove("drag");
  });
  document.addEventListener("drop", event => {
    area.classList.remove("drag");
    if (!event.dataTransfer.types.includes("Files")) return;
    event.preventDefault();
    convert(event.dataTransfer.files);
  });
  choose.disabled = demo.disabled = false;
})();
