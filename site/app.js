"use strict";
(() => {
  const local = window.splanOffline;
  const base = document.currentScript.src;
  const area = document.getElementById("convert");
  const file = document.getElementById("file");
  const choose = document.getElementById("choose");
  const demo = document.getElementById("demo");
  const view = document.getElementById("view");
  const viewLabel = view?.textContent;
  const compareDemo = document.getElementById("compare-demo");
  const sampleSheet = document.getElementById("sample-sheet");
  const frameDemo = document.getElementById("frame-demo");
  const indicator = document.getElementById("indicator");
  const relay = document.getElementById("relay");
  const variants = document.getElementById("variants");
  const partsFirst = Boolean(document.getElementById("parts-example"));
  const cadMode = document.getElementById("librecad");
  const profileNote = document.getElementById("profile-note");
  const status = document.getElementById("status");
  const copy = JSON.parse(area.dataset.messages);
  const feedback = document.getElementById("feedback");
  const failure = document.getElementById("failure");
  const share = document.getElementById("share");
  const shareStatus = document.getElementById("share-status");
  const previous = document.getElementById("previous");
  const engine = local ? local.worker : new URL("worker.js", base);
  if (!local) engine.searchParams.set("v", area.dataset.engine);
  const maxBytes = 16 * 1024 * 1024;
  let download, notes;
  status.tabIndex = -1;

  // Never include a file name, blob URL, query string or fragment in a shared link.
  if (share) share.hidden = false;
  if (share) share.onclick = async () => {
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
    if (error) status.focus();
  }

  function clearDownload() {
    if (download) URL.revokeObjectURL(download.href);
    download = notes = null;
    if (cadMode && profileNote) {
      cadMode.onchange = null;
      profileNote.textContent = "";
    }
    previous.replaceChildren();
    previous.hidden = true;
  }

  function drawingReady(output) {
    return !output.failed && !output.error && output.data?.byteLength &&
      ["dxf", "zip"].includes(output.ext);
  }

  function publishDrawing(output, inputName) {
    const {ext, data, sheets, texts, objects, warnings = []} = output;
    const details = document.createElement("div");
    for (const text of ext === "zip" ? [copy.zip, ...warnings] : warnings) {
      const p = document.createElement("p");
      p.textContent = text;
      details.append(p);
    }
    const link = document.createElement("a");
    const type = ext === "zip" ? "application/zip" : "image/vnd.dxf";
    link.href = URL.createObjectURL(new Blob([data], {type}));
    link.download = (inputName.slice(0, -5) || "sPlan") + "." + ext;
    link.textContent = copy.download + " " + link.download + " ↓";
    link.className = "primary";

    // Keep the last result available until a replacement is ready.
    clearDownload();
    if (view) view.textContent = viewLabel;
    // Toggling the profile never regenerates a current or previous download.
    if (cadMode && profileNote) {
      const builtForLibreCAD = Boolean(output.libreCAD);
      cadMode.onchange = () => {
        profileNote.textContent = cadMode.checked === builtForLibreCAD ? "" : copy.profileChanged;
      };
      cadMode.onchange();
    }
    download = link;
    notes = details;
    message([copy.done, copy.sheets + " " + sheets, copy.objects + " " + objects,
      copy.texts + " " + texts].join(" · "));
    status.append(document.createElement("br"), link, notes);
    feedback.hidden = false;
    return link;
  }

  async function showResult(output, inputName, source, reopen, listing) {
    const ready = listing ? output.sheetInfo?.length && output.sourceBytes?.byteLength : drawingReady(output);
    if (!ready) {
      message(output.error || copy.failed, true);
      return false;
    }
    output.sourceName = inputName;
    const bytes = output.sourceBytes;
    delete output.sourceBytes;
    const mode = output.libreCAD;
    const code = output.encoding || "auto";
    // Export a selection from this snapshot, not a changed file or the
    // current state of the LibreCAD checkbox on the landing page.
    window.splanSubset = bytes ? (indices, format, phase, controller) => {
      const original = {name:inputName, size:bytes.byteLength, arrayBuffer:() => bytes.slice(0)};
      return run([original], "", code, mode, phase, controller, indices, format);
    } : null;
    const encoding = document.getElementById("encoding");
    if (encoding) {
      encoding.parentElement.hidden = !output.encoding;
      encoding.value = output.encoding || "";
      // Reuse the same bytes when switching a legacy code page.
      encoding.onchange = output.encoding && bytes ? () => {
        const selected = encoding.value;
        encoding.value = code;
        document.getElementById("drawing").close();
        // Built-in examples have a snapshot but no File from the picker.
        void convert([source || {name:inputName}], "", selected, false, bytes);
      } : null;
    }
    if (listing) {
      clearDownload();
      view.textContent = document.getElementById("parts-toggle").dataset.title + " ↗";
      message(inputName + " · " + copy.sheets + " " + output.sheetInfo.length);
      feedback.hidden = false;
    } else {
      publishDrawing(output, inputName).focus();
    }
    window.splanFolderOpened?.(source);
    // A list has no CAD download yet. Install one only after the user opens
    // a drawing from the same snapshot and the viewer accepts the result.
    const publish = listing ? result => {
      if (!drawingReady(result)) throw new Error(copy.failed);
      return publishDrawing(result, inputName);
    } : null;
    try {
      await window.splanPreview?.(output, download?.download, download?.href, reopen, publish);
    } catch {
      // Normal conversion still has a usable download if the preview fails.
      if (listing) { message(copy.failed, true); return false; }
    }
    return Boolean(listing || output.previews?.length);
  }

  async function readDemo(signal, name) {
    if (local) return local.read(name);
    const response = await fetch(new URL(name, base), {signal});
    if (!response.ok) throw new Error();
    return response.arrayBuffer();
  }

  // Use a fresh worker per drawing to release the Go heap and all file data.
  async function run(files, sample, encoding, libreCAD, phase, controller, indices, format) {
    const source = files[0];
    const fail = error => ({error});
    if (!sample) {
      if (files.length !== 1) return fail(copy.invalid);
      const {name, size} = source;
      if (/\.spl$/i.test(name)) return fail(copy.legacy);
      if (!/\.spl[78]$/i.test(name)) return fail(copy.invalid);
      if (!size) return fail(copy.empty);
      if (size > maxBytes) return fail(copy.size);
    }
    const stopped = new Promise((_, reject) => { controller.signal.onabort = reject; });
    let worker, timedOut = false;
    const timer = setTimeout(() => { timedOut = true; controller.abort(); }, 90000);
    try {
      const lang = document.documentElement.lang === "ru" ? "ru" : "en";
      const read = sample ? readDemo(controller.signal, sample) : source.arrayBuffer();
      const buffer = await Promise.race([read, stopped]);
      if (!buffer.byteLength) return fail(copy.empty);
      if (buffer.byteLength > maxBytes) return fail(copy.size);
      const header = String.fromCharCode(...new Uint8Array(buffer, 0, Math.min(8, buffer.byteLength)));
      if (header !== "\x07SPLAN70" && header !== "\x07SPLAN80") {
        if (/^\x07SPLAN[0-7]\d$/.test(header)) return fail(copy.legacy);
        // Mirror signatureMessage in the desktop reader without starting a worker.
        const head = String.fromCharCode(...new Uint8Array(buffer, 0, Math.min(256, buffer.byteLength)))
          .replace(/^(?:\xef\xbb\xbf)?[ \t\r\n\f]*/, "");
        if (/^(?:<!doctype[ \t\r\n\f]+html|<html)[ \t\r\n\f>]/i.test(head)) return fail(copy.htmlPage);
        if (/^version https:\/\/git-lfs\.github\.com\/spec\/v1\r?\noid sha256:[0-9a-f]{64}\r?\nsize [0-9]+(?:\r?\n|$)/.test(head)) {
          return fail(copy.lfsPointer);
        }
        return fail(copy.signature);
      }
      phase.textContent = copy.loading;
      worker = new Worker(engine);
      const result = new Promise((resolve, reject) => {
        worker.onmessage = ({data}) => {
          if (data?.phase === "converting") {
            phase.textContent = format === "listing" ? document.getElementById("count-message").dataset.wait : copy.busy;
          } else resolve(data);
        };
        worker.onerror = worker.onmessageerror = reject;
        const wasm = local?.read("wasm");
        worker.postMessage({buffer, lang, libreCAD, encoding, wasm, indices, format, partsLang:format ? document.documentElement.lang : ""}, wasm ? [buffer, wasm] : [buffer]);
      });
      return await Promise.race([result, stopped]);
    } catch {
      if (timedOut) return fail(copy.timeout);
      if (controller.signal.aborted) return {cancelled:true};
      return fail(copy.failed);
    } finally {
      clearTimeout(timer);
      worker?.terminate();
    }
  }

  // Comparison never replaces the primary drawing or its download.
  window.splanSecond = async (files, encoding, libreCAD, phase, controller) => {
    phase.textContent = copy.reading;
    const result = await run(files, "", encoding, libreCAD, phase, controller);
    if (!result.previews?.length) return {error:result.error || copy.failed};
    return {pages:result.previews, encoding:result.encoding, warnings:result.warnings};
  };

  async function convert(files, sample = "", encoding = "auto", reopen = false, snapshot) {
    if (choose.disabled) return;
    if (download && previous.hidden) {
      download.textContent = copy.previous + " " + download.download + " ↓";
      previous.replaceChildren(download, notes);
      previous.hidden = false;
      if (view) view.textContent = view.dataset.previous + " ↗";
    } else if (!download && view && !view.hidden) {
      // A failed or cancelled replacement still allows opening the old list.
      view.textContent = copy.previous + " · " + document.getElementById("drawing-file").textContent + " ↗";
    }
    // A drop's FileList is only available during the synchronous event.
    const source = files[0];
    const libreCAD = Boolean(cadMode?.checked);
    // A file may be coming from a slow cloud-backed picker. Allow cancellation
    // during the read as well as while downloading or running WebAssembly.
    const controller = new AbortController();
    const phase = document.createElement("span");
    phase.textContent = copy.reading;
    const progress = document.createElement("progress");
    progress.setAttribute("aria-hidden", "true");
    const cancel = document.createElement("button");
    cancel.type = "button";
    cancel.textContent = copy.cancel;
    cancel.onclick = () => controller.abort();
    choose.disabled = demo.disabled = true;
    if (view) view.disabled = true;
    if (compareDemo) compareDemo.disabled = true;
    if (sampleSheet) sampleSheet.disabled = true;
    if (relay) relay.disabled = true;
    if (variants) variants.disabled = true;
    if (indicator) indicator.disabled = true;
    if (frameDemo) frameDemo.disabled = true;
    if (cadMode) cadMode.disabled = true;
    message("");
    status.append(phase, document.createElement("br"), progress, document.createElement("br"), cancel);
    status.scrollIntoView({block: "nearest"});
    try {
      const inputs = snapshot ? [{name: source.name, size: snapshot.byteLength,
        arrayBuffer: () => snapshot.slice(0)}] : files;
      const listing = partsFirst && (!snapshot || window.splanParts.active());
      const result = await run(inputs, sample, encoding, libreCAD, phase, controller,
        undefined, listing ? "listing" : undefined);
      if (result.cancelled) {
        message(copy.cancelled);
        choose.focus();
        return;
      }
      if (view) view.disabled = false;
      result.libreCAD = libreCAD;
      result.recoded = encoding !== "auto";
      return await showResult(result, sample || source?.name, source, reopen || result.recoded, listing);
    } finally {
      if (view) view.disabled = false;
      if (compareDemo) compareDemo.disabled = false;
      choose.disabled = demo.disabled = false;
      if (sampleSheet) sampleSheet.disabled = false;
      if (relay) relay.disabled = false;
      if (variants) variants.disabled = false;
      if (indicator) indicator.disabled = false;
      if (frameDemo) frameDemo.disabled = false;
      if (cadMode) cadMode.disabled = false;
    }
  }

  window.splanFolder?.(source => convert([source]));
  choose.onclick = () => { file.value = ""; file.click(); };
  file.onchange = () => {
    if (!file.files.length) return;
    const files = Array.from(file.files);
    file.value = "";
    return convert(files);
  };
  demo.onclick = () => convert([], "demo.spl8");
  if (indicator) {
    indicator.disabled = false;
    indicator.onclick = () => convert([], "indicator.spl8");
  }
  // Keep the public A4 trial separate from the user's current file and settings.
  const trial = document.getElementById("trial-unframed");
  if (trial) {
    const progress = document.getElementById("trial-status");
    trial.hidden = false;
    trial.onclick = async () => {
      trial.disabled = true;
      progress.textContent = copy.reading;
      try {
        const result = await run([], "indicator.spl8", "auto", false, progress, new AbortController(), [0], "unframed");
        if (!drawingReady(result) || result.ext !== "dxf" || result.sheets !== 1 || result.unframed !== true) {
          progress.textContent = result.error || copy.failed;
          return;
        }
        // Reuse the same link if the browser requires another tap to download.
        const link = document.createElement("a");
        link.download = "indicator_001_no_frame.dxf";
        link.textContent = trial.textContent;
        link.href = URL.createObjectURL(new Blob([result.data], {type:"image/vnd.dxf"}));
        trial.replaceWith(link);
        progress.textContent = (result.warnings || []).join(" ");
        link.click();
      } catch {
        progress.textContent = copy.failed;
      } finally {
        trial.disabled = false;
      }
    };
  }
  if (frameDemo) {
    frameDemo.disabled = false;
    frameDemo.onclick = async () => {
      if (await convert([], "indicator.spl8")) {
        const check = document.getElementById("frame-check");
        if (!check.hidden) check.open = true;
      }
    };
  }
  if (relay) {
    relay.disabled = false;
    relay.onclick = () => convert([], "relay.spl7");
  }
  if (variants) {
    variants.disabled = false;
    variants.onclick = () => convert([], "variants.spl8");
  }
  if (sampleSheet) { sampleSheet.disabled = false; sampleSheet.onclick = demo.onclick; }
  if (compareDemo) {
    compareDemo.disabled = false;
    compareDemo.onclick = async () => {
      if (await convert([], "variants.spl8")) document.getElementById("compare").click();
    };
  }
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
    if (window.splanCompare?.active) return window.splanCompare.load(event.dataTransfer.files);
    // A modal would hide errors and the cancel button behind the old sheet.
    // Keep the previous result available and reopen only on a successful drop.
    const dialog = document.getElementById("drawing");
    const reopen = dialog?.open && !choose.disabled;
    if (reopen) dialog.close();
    return convert(event.dataTransfer.files, "", "auto", reopen);
  });
  choose.disabled = demo.disabled = false;
  // Only the bundled public examples can be opened through shared links.
  if (sampleSheet && location.hash === "#demo") demo.click();
  if (frameDemo && location.hash === "#frame") frameDemo.click();
  if (indicator && location.hash === "#a4") indicator.click();
  if (relay && location.hash === "#spl7") relay.click();
  if (variants && location.hash === "#sheets") variants.click();
  if (compareDemo && location.hash === "#compare") compareDemo.click();
})();
