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
  const search = byId("find-label");
  const match = byId("match");
  const next = byId("next-match");
  const prev = byId("prev-match");
  let pages, filename, blob, marked, zoom, drag, timer;
  let parsed, labels, results, current;
  const makeImage = text => URL.createObjectURL(new Blob([text], {type: "image/svg+xml;charset=utf-8"}));

  function clearImage() {
    clearTimeout(timer);
    timer = null;
    search.value = match.textContent = "";
    prev.disabled = next.disabled = true;
    image.removeAttribute("src");
    save.removeAttribute("href");
    if (blob) URL.revokeObjectURL(blob);
    if (marked) URL.revokeObjectURL(marked);
    blob = marked = parsed = labels = drag = null;
    results = [];
  }
  function scale(level, x = pane.clientWidth / 2, y = pane.clientHeight / 2) {
    const cx = (pane.scrollLeft + x) / (pane.scrollWidth || 1);
    const cy = (pane.scrollTop + y) / (pane.scrollHeight || 1);
    zoom = Math.min(5, Math.max(0, level));
    pane.dataset.zoom = String(zoom);
    less.disabled = !zoom;
    more.disabled = zoom === 5;
    pane.scrollLeft = zoom ? cx * pane.scrollWidth - x : 0;
    pane.scrollTop = zoom ? cy * pane.scrollHeight - y : 0;
  }
  function show() {
    clearImage();
    const i = select.selectedIndex;
    const page = pages[i];
    byId("dimensions").textContent = page.width + " × " + page.height + " mm";
    const available = Boolean(page.svg);
    pane.hidden = byId("zoom").hidden = byId("find-tools").hidden = !available;
    byId("unavailable").hidden = available;
    byId("no-images").hidden = !available || !page.skipped;
    byId("has-images").hidden = !available || !page.images || !!page.skipped;
    save.hidden = !available || !!page.images;
    if (!available) return;
    blob = makeImage(page.svg);
    image.src = blob;
    if (!page.images) {
      save.href = blob;
      save.download = filename + (pages.length > 1 ? "_" + String(i+1).padStart(3, "0") : "") + ".svg";
    }
    scale(0);
  }

  // Search visible text only. Reuse the parsed sheet until the dialog closes.
  // Position a temporary rectangle in the same local coordinates as FIT text.
  function highlight(step) {
    if (marked) {
      URL.revokeObjectURL(marked);
      marked = null;
    }
    if (!results.length) {
      match.textContent = search.value.trim() ? match.dataset.empty : "";
      image.src = blob;
      return;
    }
    current = (current + step + results.length) % results.length;
    match.textContent = (current + 1) + " / " + results.length;
    const text = results[current];
    const width = Number(text.getAttribute("textLength"));
    const height = Number(text.getAttribute("font-size"));
    const transform = text.getAttribute("transform");
    const [x, y, angle] = transform.match(/-?[\d.]+/g).map(Number);
    const rect = parsed.createElementNS("http://www.w3.org/2000/svg", "rect");
    for (const [k, v] of Object.entries({x:-1, y:-height, width:width + 2, height:height * 1.4,
      transform, fill:"#ffdf63", stroke:"#b24e00", "stroke-width":.25})) {
      rect.setAttribute(k, v);
    }
    text.before(rect);
    marked = makeImage(new XMLSerializer().serializeToString(parsed.documentElement));
    rect.remove();
    image.src = marked;
    const page = pages[select.selectedIndex];
    const initial = Math.min(pane.clientWidth / page.width, pane.clientHeight / page.height);
    const ideal = Math.min(pane.clientWidth * .7 / (width + 2), 36 / Math.max(.1, height));
    scale(Math.max(1, Math.floor(Math.log2(ideal / initial))));
    const ratio = Math.min(pane.scrollWidth / page.width, pane.scrollHeight / page.height);
    const rad = angle * Math.PI / 180;
    pane.scrollLeft = (pane.scrollWidth - pane.clientWidth) / 2 + (x + width / 2 * Math.cos(rad) - page.width / 2) * ratio;
    pane.scrollTop = (pane.scrollHeight - pane.clientHeight) / 2 + (y + width / 2 * Math.sin(rad) - page.height / 2) * ratio;
  }
  function find() {
    clearTimeout(timer);
    timer = null;
    const needle = search.value.trim().toLowerCase();
    if (needle && !parsed) {
      parsed = new DOMParser().parseFromString(pages[select.selectedIndex].svg, "image/svg+xml");
      labels = Array.from(parsed.getElementsByTagName("text"));
    }
    results = needle ? labels.filter(label => label.textContent.toLowerCase().includes(needle)) : [];
    prev.disabled = next.disabled = results.length < 2;
    current = 0;
    highlight(0);
  }
  search.oninput = () => { clearTimeout(timer); timer = setTimeout(find, 180); };
  search.onkeydown = event => {
    if (event.key !== "Enter") return;
    event.preventDefault();
    if (timer) find();
    else highlight(event.shiftKey ? -1 : 1);
  };
  prev.onclick = () => highlight(-1);
  next.onclick = () => highlight(1);

  pane.addEventListener("wheel", event => {
    if (event.ctrlKey || !event.deltaY) return;
    event.preventDefault();
    const box = pane.getBoundingClientRect();
    scale(zoom - Math.sign(event.deltaY), event.clientX - box.left, event.clientY - box.top);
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
    pane.hidden = byId("zoom").hidden = byId("find-tools").hidden = save.hidden = true;
    byId("unavailable").hidden = false;
  };
  less.onclick = () => scale(zoom - 1);
  more.onclick = () => scale(zoom + 1);
  byId("fit").onclick = () => scale(0);
  select.onchange = show;
  byId("close").onclick = () => dialog.close();
  dialog.onclose = () => { if (!dialog.open) clearImage(); };
  open.onclick = () => { dialog.showModal(); show(); };
  window.splanPreview = ({previews}, name, href) => {
    if (dialog.open) dialog.close();
    open.hidden = true;
    pages = previews;
    if (!pages?.length || !dialog.showModal) return;
    const cad = byId("save-cad");
    cad.href = href;
    cad.download = name;
    cad.textContent = JSON.parse(byId("convert").dataset.messages).download + " " + name.slice(-3).toUpperCase() + " ↓";
    filename = name.slice(0, -4);
    byId("drawing-file").textContent = filename + ".spl8";
    select.replaceChildren();
    for (let i = 0; i < pages.length; i++) select.add(new Option((i+1) + " / " + pages.length));
    open.hidden = false;
    if (document.body.dataset.viewer === "auto") open.click();
  };
})();
