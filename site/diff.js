// Compare the closed SVG vocabulary emitted by preview.go, never outside SVG.
// Do not rasterize: a second coincident line and a tiny gap must be detectable.
"use strict";
(() => {
  function objects(page) {
    if (!page) return [];
    const svg = page.svg;
    const paper = '<rect width="100%" height="100%" fill="white"/>';
    const start = svg.indexOf(paper);
    if (start < 0 || !svg.endsWith("</svg>")) throw new Error("Missing preview");
    const token = /<(?:path|circle|image) [^>]*\/>|<text [^>]*>[^<]*<\/text>/gy;
    const result = [];
    token.lastIndex = start + paper.length;
    while (token.lastIndex < svg.length - 6) {
      const m = token.exec(svg);
      if (!m) throw new Error("Unexpected preview element");
      result.push(m[0]);
    }
    return result;
  }

  // Match identical records one for one, in arrival order. Do not search
  // through every possible pair or drop duplicate objects through a Set.
  function diff(a, b) {
    const left = objects(a), right = objects(b);
    const positions = new Map();
    for (let i = left.length - 1; i >= 0; --i) {
      if (!positions.has(left[i])) positions.set(left[i], []);
      positions.get(left[i]).push(i);
    }
    const added = [], common = [];
    let order = false, last = -1;
    for (const part of right) {
      const i = positions.get(part)?.pop();
      if (i === undefined) {
        added.push(part);
      } else {
        common.push(part);
        left[i] = null;
        if (i < last) order = true;
        last = i;
      }
    }
    const removed = left.filter(Boolean);
    return {removed, added, common, order,
      size: Boolean(a && b && (a.width !== b.width || a.height !== b.height)),
      raster: Boolean(a?.images || b?.images), skipped: Boolean(a?.skipped || b?.skipped),
      width: Math.max(a?.width || 0, b?.width || 0), height: Math.max(a?.height || 0, b?.height || 0)};
  }

  // Compute a focus point in paper coordinates. Only the opening tag
  // contains geometry. Never parse coordinates out of a label or image.
  function bounds(part) {
    const nums = key => {
      const i = part.indexOf(' ' + key + '="') + key.length + 3;
      return (part.slice(i, part.indexOf('"', i)).match(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/gi) || []).map(Number);
    };
    let points;
    if (part.startsWith("<text ")) {
      const [x,y,angle] = nums("transform");
      const radians = Math.PI * angle / 180, w = nums("textLength")[0], h = nums("font-size")[0];
      const dx = w * Math.cos(radians), dy = w * Math.sin(radians);
      return [x + dx/2, y + dy/2, Math.max(h, Math.abs(dx)), Math.max(h, Math.abs(dy))];
    } else if (part.startsWith("<circle ")) {
      const d = nums("r")[0]*2;
      return [nums("cx")[0], nums("cy")[0], d, d];
    } else if (part.startsWith("<image ")) {
      const [u,v,s,t,x,y] = nums("transform");
      points = [x,y,x+u,y+v,x+s,y+t,x+u+s,y+v+t];
    } else {
      points = nums("d");
    }
    let x1=Infinity, x2=-Infinity, y1=Infinity, y2=-Infinity;
    for (let i=0; i<points.length; i+=2) {
      x1=Math.min(x1,points[i]); x2=Math.max(x2,points[i]);
      y1=Math.min(y1,points[i+1]); y2=Math.max(y2,points[i+1]);
    }
    return [(x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1];
  }

  // Preserve geometry and font attributes. Added shapes are solid blue,
  // removed shapes are red and dashed. Keep text readable on a shared baseline.
  function tint(part, before) {
    const color = before ? "#bd3049" : "#0063c5";
    if (part.startsWith("<image ")) {
      const [x,y,w,h] = bounds(part);
      return '<g opacity=".56">' + part + '</g><rect x="' + (x-w/2) + '" y="' + (y-h/2) +
        '" width="' + w + '" height="' + h + '" stroke="' + color + '" ' +
        (before ? 'stroke-width="1.1" stroke-dasharray="2 1"' : 'stroke-width=".55"') + '/>';
    }
    if (part.startsWith("<text ")) {
      const attr = key => part.split(' ' + key + '="',2)[1].split('"',1)[0];
      const width = Number(attr("textLength")), h = Number(attr("font-size"));
      const box = '<rect transform="' + attr("transform") + '" x="-.4" y="' + (-h*.9) + '" width="' +
        (width+.8) + '" height="' + (h*1.2) + '" fill="' + (before ? '#ffe0dc' : '#d6ecff') +
        '" stroke="' + color + '" stroke-width=".18"' + (before ? ' stroke-dasharray="1 .5"' : '') + '/>';
      return box + part.replace(/ fill="[^"]*"/, ' fill="' + color + '"');
    }
    const style = before ? ' stroke-dasharray="1.45 .65"' : "";
    if (part.includes(' fill="')) {
      return part.replace(/ fill="[^"]*"/, ' fill="' + color + '" fill-opacity=".55" stroke="' + color + '" stroke-width=".32"' + style);
    }
    return part.replace(/ stroke="[^"]*"/, ' stroke="' + color + '"')
      .replace(/ stroke-dasharray="[^"]*"/, "")
      .replace(/ stroke-width="([^"]*)"/, (_, value) => ' stroke-width="' + (Math.max(.45, +value) + (before ? .52 : 0)) + '"' + style);
  }

  function overlay(d) {
    const {width:w, height:h} = d;
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + 'mm" height="' + h +
      'mm" viewBox="0 0 ' + w + " " + h + '" font-family="Arial,sans-serif" fill="none" stroke-linejoin="round" stroke-linecap="round">' +
      '<rect width="100%" height="100%" fill="white"/><g opacity=".34">' + d.common.join("") +
      '</g>' + d.removed.map(p=>tint(p,true)).join("") + d.added.map(p=>tint(p,false)).join("") + '</svg>';
  }
  window.splanDiff = {diff, bounds, overlay};
})();
