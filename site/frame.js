// A diagnostic overlay, separate from the image, print path and saved SVG.
"use strict";
(() => {
  const geometry = window.splanFrameGeometry;
  const get = id => document.getElementById(id);
  const panel = get("frame-check");
  if (!panel || !geometry) return;
  const layer = get("frame-layer");
  const form = get("frame-form");
  const result = get("frame-result");
  const gaps = get("frame-gaps");
  const format = new Intl.NumberFormat(document.documentElement.lang, {maximumFractionDigits:2});
  let sheet, load, fit;

  function line(x1, y1, x2, y2, missing) {
    const segment = document.createElementNS(layer.namespaceURI, "line");
    for (const [key, value] of Object.entries({x1, y1, x2, y2})) segment.setAttribute(key, value);
    if (missing) segment.classList.add("gap");
    layer.append(segment);
  }

  function show(edge) {
    const {x1, y1, x2, y2, missing} = edge;
    const vertical = x1 === x2;
    // Bound the overlay even for a border made of thousands of short strokes.
    if (!missing || edge.gaps.length > 64) {
      line(x1, y1, x2, y2, Boolean(missing));
      if (!missing) return;
    } else {
      const part = (a, b, gap) => {
        if (a >= b) return;
        if (vertical) line(x1, a, x1, b, gap);
        else line(a, y1, b, y1, gap);
      };
      let cursor = vertical ? y1 : x1;
      for (const [a, b] of edge.gaps) {
        part(cursor, a, false);
        part(a, b, true);
        cursor = b;
      }
      part(cursor, vertical ? y2 : x2, false);
    }
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = gaps.dataset[edge.key] + " · " + format.format(missing);
    button.title = gaps.dataset.zoom;
    button.setAttribute("aria-label", button.textContent + " · " + gaps.dataset.zoom);
    button.onclick = () => {
      const [a, b] = edge.gaps[0];
      const at = (a + b) / 2;
      fit(sheet.width, sheet.height, vertical ? x1 : at, vertical ? at : y1, 20, 20);
      get("paper").scrollIntoView({block:"nearest"});
      get("paper").focus({preventScroll:true});
    };
    gaps.append(button);
  }

  function render() {
    layer.toggleAttribute("hidden", true);
    layer.replaceChildren();
    gaps.replaceChildren();
    result.value = "";
    if (!panel.open || panel.hidden || get("frame-tools").hidden) return;
    const {width, height} = sheet;
    const edges = geometry.check(load(), width, height, form.value === "2a");
    for (const edge of edges) show(edge);
    result.value = gaps.childElementCount ? result.dataset.gap : result.dataset.match;
    layer.setAttribute("viewBox", "0 0 " + width + " " + height);
    layer.removeAttribute("hidden");
  }

  form.onchange = render;
  panel.ontoggle = () => {
    render();
    if (!panel.open || panel.hidden) return;
    // WebKit can ignore scrollIntoView on a just-opened modal. Scroll
    // only the dialog, after its layout has settled, keeping the sheet visible.
    requestAnimationFrame(() => {
      if (!panel.open || panel.hidden) return;
      const dialog = get("drawing");
      const target = get("frame-tools").hidden ? get("frame-orientation") : result;
      const below = target.getBoundingClientRect().bottom - dialog.getBoundingClientRect().bottom;
      if (below > -8) dialog.scrollTop += Math.ceil(below + 8);
    });
  };
  window.splanFrame = (page, parse, index, fitBox) => {
    panel.open = false;
    sheet = page;
    load = parse;
    fit = fitBox;
    const size = page && geometry.format(page.width, page.height);
    panel.hidden = !size;
    render();
    if (!size) return;
    get("frame-size").textContent = size;
    const landscape = size === "A4" && page.width > page.height;
    get("frame-orientation").hidden = !landscape;
    get("frame-tools").hidden = landscape;
    form.value = index > 0 ? "2a" : "1";
  };
})();
