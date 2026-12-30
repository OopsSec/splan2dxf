// The overlay shares the image's viewBox. Map through its actual browser
// transform so centering, device pixels, scrolling and zoom all cancel out.
"use strict";
(() => {
  const get = id => document.getElementById(id);
  const toggle = get("measure");
  const pane = get("paper");
  const layer = get("ruler");
  const snap = get("snap");
  const line = get("segment");
  const start = get("start-point");
  const end = get("end-point");
  const length = get("length");
  const format = new Intl.NumberFormat(document.documentElement.lang, {
    minimumFractionDigits:2, maximumFractionDigits:2
  });
  let sheet, anchors, load, first, last, down;
  const onPaper = get("paper-length");
  // The largest fitted paper is A3. Its diagonal is under 1,000 mm.
  // Reserve the longest reading even when a large font wraps the units.
  onPaper.dataset.reserve = onPaper.dataset.caption + " ≈ " + format.format(999.99) + " " + length.dataset.unit;
  let printScale;
  function updatePrintLength() {
    onPaper.hidden = !(printScale > 0 && printScale < 1);
    // Reserve the same space before and after picking the second point.
    const value = first && last
      ? " ≈ " + format.format(Math.hypot(last.x - first.x, last.y - first.y) * printScale) + " " + length.dataset.unit
      : " · " + format.format(printScale * 100) + " %";
    onPaper.value = onPaper.hidden ? "" : onPaper.dataset.caption + value;
  }
  window.splanRulerScale = scale => {
    printScale = scale;
    updatePrintLength();
  };
  const active = () => toggle.getAttribute("aria-pressed") === "true";

  // Only our converter's absolute M/L paths and circles are indexed. Do
  // not snap to Bézier control points, filled areas or bitmap placeholders.
  function points(doc) {
    const pts = [];
    for (const c of doc.getElementsByTagName("circle")) {
      pts.push([+c.getAttribute("cx"), +c.getAttribute("cy")]);
    }
    for (const path of doc.getElementsByTagName("path")) {
      const d = path.getAttribute("d");
      if (!path.hasAttribute("stroke") || d.includes(" M")) continue;
      const coords = d.match(/-?[\d.]+/g).map(Number);
      const stride = d.includes(" C") ? 6 : 2;
      for (let i = 0; i < coords.length; i += stride) pts.push([coords[i],coords[i+1]]);
    }
    return pts;
  }
  function position(event) {
    const m = layer.getScreenCTM();
    if (!m?.a) return;
    const p = new DOMPoint(event.clientX, event.clientY).matrixTransform(m.inverse());
    if (p.x < 0 || p.y < 0 || p.x > sheet.width || p.y > sheet.height) return;
    if (snap.checked && !event.altKey) {
      anchors ??= points(load());
      let best = (9 / m.a) ** 2;
      let near;
      for (const [x, y] of anchors) {
        if (x < 0 || y < 0 || x > sheet.width || y > sheet.height) continue;
        const dist = (p.x-x)**2 + (p.y-y)**2;
        if (dist < best) { near = {x, y, snapped:true}; best = dist; }
      }
      if (near) return near;
    }
    return p;
  }
  function draw(hover) {
    if (!active()) return;
    const factor = layer.getScreenCTM()?.a;
    if (!factor) return;
    const radius = 5 / factor;
    const mark = (circle, p) => {
      circle.setAttribute("visibility", p ? "visible" : "hidden");
      if (!p) return;
      circle.setAttribute("cx",p.x);
      circle.setAttribute("cy",p.y);
      circle.setAttribute("r",radius);
      circle.classList.toggle("snapped", !!p.snapped);
    };
    const aim = last || hover;
    mark(start, first);
    mark(end, aim);
    line.setAttribute("visibility", first && aim ? "visible" : "hidden");
    if (!first || !aim) return;
    line.setAttribute("x1", first.x);
    line.setAttribute("y1", first.y);
    line.setAttribute("x2", aim.x);
    line.setAttribute("y2", aim.y);
  }
  function change(on) {
    first = last = down = null;
    toggle.setAttribute("aria-pressed", String(on));
    pane.classList.toggle("measuring", on);
    get("ruler-tools").hidden = !on;
    layer.toggleAttribute("hidden", !on);
    length.value = on ? length.dataset.start : "";
    updatePrintLength();
    draw();
  }
  toggle.onclick = () => change(!active());
  get("drawing").addEventListener("cancel", event => {
    if (active()) { event.preventDefault(); change(false); }
  });
  pane.addEventListener("pointerdown", event => {
    down = active() && event.button === 0 && event.isPrimary && event.target === get("drawing-image")
      ? {x:event.clientX, y:event.clientY, id:event.pointerId} : null;
  });
  pane.addEventListener("pointermove", event => {
    if (!active()) return;
    if (down && Math.hypot(event.clientX-down.x,event.clientY-down.y) > 5) down = null;
    if (!event.buttons && !last) draw(position(event));
  });
  pane.addEventListener("pointerleave", () => { down = null; draw(); });
  pane.addEventListener("pointercancel", () => { down = null; draw(); });
  pane.addEventListener("scroll", () => draw());
  pane.addEventListener("pointerup", event => {
    const origin = down;
    down = null;
    if (!origin || origin.id !== event.pointerId ||
        Math.hypot(event.clientX-origin.x, event.clientY-origin.y) > 5) return;
    const p = position(event);
    if (!p) return;
    if (!first || last) {
      first = p;
      last = null;
      length.value = length.dataset.end;
    } else {
      last = p;
      const dx = last.x-first.x, dy = first.y-last.y;
      const mm = n => format.format(Math.abs(n) < .005 ? 0 : n) + " " + length.dataset.unit;
      length.value = mm(Math.hypot(dx,dy)) + "   ·   ΔX " + mm(dx) + "   ·   ΔY " + mm(dy);
    }
    updatePrintLength();
    draw();
  });
  if (window.ResizeObserver) new ResizeObserver(() => draw()).observe(get("stage"));
  window.splanRuler = (page, parse) => {
    change(false);
    sheet = page;
    anchors = null;
    load = parse;
    toggle.hidden = !page;
    if (page) layer.setAttribute("viewBox", "0 0 " + page.width + " " + page.height);
  };
})();
