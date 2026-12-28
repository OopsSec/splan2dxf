"use strict";
(() => {
  const base = document.currentScript.src;
  const area = document.getElementById("convert");
  const file = document.getElementById("file");
  const choose = document.getElementById("choose");
  const demo = document.getElementById("demo");
  const status = document.getElementById("status");
  const copy = JSON.parse(area.dataset.messages);
  const feedback = document.getElementById("feedback");
  const failure = document.getElementById("failure");
  const share = document.getElementById("share");
  const shareStatus = document.getElementById("share-status");
  const previous = document.getElementById("previous");
  const engine = new URL("worker.js", base);
  engine.searchParams.set("v", area.dataset.engine);
  const maxBytes = 16 * 1024 * 1024;
  let download;

  // Never include a file name, blob URL, query string or fragment in a shared link.
  share.hidden = false;
  share.onclick = async () => {
    const link = document.querySelector('link[rel="canonical"]').href;
    try {
      await navigator.clipboard.writeText(link);
      shareStatus.textContent = share.dataset.copied;
    } catch {
      shareStatus.textContent = link;
    }
  };

  function message(text, error = false) {
    feedback.hidden = true;
    failure.hidden = !error;
    status.classList.toggle("error", error);
    status.textContent = text;
  }

  function showResult(output, inputName) {
    if (output.failed || output.error || !output.data?.byteLength ||
        !["dxf", "zip"].includes(output.ext)) {
      message(output.error || copy.failed, true);
      return;
    }
    const {ext, data, sheets, texts, objects, warnings = []} = output;
    const link = document.createElement("a");
    const type = ext === "zip" ? "application/zip" : "image/vnd.dxf";
    link.href = URL.createObjectURL(new Blob([data], {type}));
    link.download = (inputName.slice(0, -5) || "sPlan") + "." + ext;
    link.textContent = copy.download + " " + link.download + " ↓";
    link.className = "primary";

    // Keep the last result available until a replacement is ready.
    if (download) URL.revokeObjectURL(download.href);
    previous.replaceChildren();
    previous.hidden = true;
    download = link;
    message([copy.done, copy.sheets + " " + sheets, copy.objects + " " + objects,
      copy.texts + " " + texts].join(" · "));
    status.append(document.createElement("br"), link);
    for (const text of ext === "zip" ? [copy.zip, ...warnings] : warnings) {
      const p = document.createElement("p");
      p.textContent = text;
      status.append(p);
    }
    feedback.hidden = false;
    link.focus();
  }

  // Use a fresh worker per drawing to release the Go heap and all file data.
  async function convert(files, sample = false) {
    if (choose.disabled) return;
    if (download) {
      download.textContent = copy.previous + " " + download.download + " ↓";
      previous.replaceChildren(download);
      previous.hidden = false;
    }
    if (!sample) {
      if (files.length !== 1) return message(copy.invalid, true);
      const {name, size} = files[0];
      if (/\.spl7?$/i.test(name)) return message(copy.legacy, true);
      if (!/\.spl8$/i.test(name)) return message(copy.invalid, true);
      if (!size) return message(copy.empty, true);
      if (size > maxBytes) return message(copy.size, true);
    }
    choose.disabled = demo.disabled = true;
    message(copy.busy);
    let worker, timer;
    try {
      const lang = document.documentElement.lang === "ru" ? "ru" : "en";
      const source = sample ? await fetch(new URL("demo.spl8", base), {signal: AbortSignal.timeout(20000)}) : files[0];
      if (sample && !source.ok) throw new Error();
      const buffer = await source.arrayBuffer();
      if (!buffer.byteLength) return message(copy.empty, true);
      if (buffer.byteLength > maxBytes) return message(copy.size, true);
      const header = String.fromCharCode(...new Uint8Array(buffer, 0, Math.min(8, buffer.byteLength)));
      if (/^\x07SPLAN[0-7]\d$/.test(header)) return message(copy.legacy, true);
      if (header !== "\x07SPLAN80") return message(copy.signature, true);
      worker = new Worker(engine);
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
  file.onchange = () => { if (file.files.length) return convert(file.files); };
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
    return convert(event.dataTransfer.files);
  });
  choose.disabled = demo.disabled = false;
})();
