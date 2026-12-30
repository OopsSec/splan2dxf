// Compare the current sheet's vector strokes with a paper drawing template.
// The preview uses millimetres from the top left. The 0.01 mm threshold
// belongs to this detector. The small extra term covers floating-point error.
"use strict";
(() => {
  const epsilon = .01 + 1e-9;
  const sizes = {A4:[210,297], A3:[297,420], A2:[420,594], A1:[594,841], A0:[841,1189]};
  function format(width, height) {
    if (!Number.isFinite(width) || !Number.isFinite(height)) return null;
    const short = Math.min(width, height), long = Math.max(width, height);
    for (const [name, [w, h]] of Object.entries(sizes)) {
      if (Math.abs(short - w) <= epsilon && Math.abs(long - h) <= epsilon) return name;
    }
    return null;
  }

  // Only preview.go's straight LINE and LWPOLYLINE paths. Fills, curves,
  // bitmap placeholders and transformed objects do not establish a border.
  function strokes(doc, add) {
    if (doc.documentElement?.hasAttribute("transform")) return;
    for (const path of doc.getElementsByTagName("path")) {
      const color = path.getAttribute("stroke");
      if (path.parentNode !== doc.documentElement || path.hasAttribute("transform") ||
          path.hasAttribute("stroke-dasharray") || !color || /^(none|white|#fff(?:fff)?)$/i.test(color)) continue;
      const d = path.getAttribute("d");
      if (!d?.startsWith("M")) continue;
      const closed = d.endsWith("Z");
      const points = d.slice(1, closed ? -1 : undefined).replaceAll(" L", " ").split(" ");
      if (points.length < 4 || points.length % 2 || !points.every(s => /^-?\d+(?:\.\d+)?$/.test(s))) continue;
      const xy = points.map(Number);
      if (!xy.every(Number.isFinite)) continue;
      if (closed) xy.push(xy[0], xy[1]);
      for (let i = 2; i < xy.length; i += 2) add(xy[i-2], xy[i-1], xy[i], xy[i+1]);
    }
  }

  // Merge projected strokes once. Gaps keep absolute sheet coordinates
  // so the overlay and the reported length always refer to the same space.
  function coverage(start, end, spans) {
    const gaps = [];
    let cursor = start;
    spans.sort((a, b) => a[0] - b[0]);
    for (const [lo, hi] of spans) {
      if (lo - cursor > epsilon) gaps.push([cursor, lo]);
      cursor = Math.max(cursor, hi);
    }
    if (end - cursor > epsilon) gaps.push([cursor, end]);
    const length = gaps.reduce((sum, [a, b]) => sum + (b - a), 0);
    return {gaps, missing:Math.round(length * 1e5) / 1e5};
  }

  function check(doc, width, height, shortForm) {
    const size = format(width, height);
    if (!size || (size === "A4" && width > height)) return [];
    const right = width - 5, bottom = height - 5;
    const left = right - 185, top = bottom - (shortForm ? 15 : 55);
    const edges = [];
    function edge(key, x1, y1, x2, y2) {
      edges.push({key, x1, y1, x2, y2, spans:[]});
    }
    edge("left", 20, 5, 20, bottom);
    edge("top", 20, 5, right, 5);
    edge("right", right, 5, right, bottom);
    edge("bottom", 20, bottom, right, bottom);
    edge("titleTop", left, top, right, top);
    if (size !== "A4") edge("titleLeft", left, top, left, bottom);

    // An internal row of Form 1 may coincide with the top of Form 2a.
    // Check box 2 (drawing designation) as well, per GOST R 2.104-2023,
    // Appendix B. The frame already covers the bottom of Form 2a.
    const a = left + 65, b = right - (shortForm ? 20 : 10);
    edge("codeLeft", a, top, a, top + 15);
    edge("codeRight", b, top, b, top + 15);
    if (!shortForm) edge("codeBottom", a, top + 15, b, top + 15);

    strokes(doc, (x, y, u, v) => {
      for (const {x1, y1, x2, y2, spans} of edges) {
        const vertical = x1 === x2;
        if (Math.abs(vertical ? x - x1 : y - y1) > epsilon ||
            Math.abs(vertical ? u - x1 : v - y1) > epsilon) continue;
        const lo = vertical ? Math.max(y1, Math.min(y, v)) : Math.max(x1, Math.min(x, u));
        const hi = vertical ? Math.min(y2, Math.max(y, v)) : Math.min(x2, Math.max(x, u));
        if (lo < hi) spans.push([lo, hi]);
      }
    });
    return edges.map(({spans, ...line}) => {
      const {x1, y1, x2, y2} = line;
      const result = x1 === x2 ? coverage(y1, y2, spans) : coverage(x1, x2, spans);
      return {...line, ...result};
    });
  }

  window.splanFrameGeometry = {format, check};
})();
