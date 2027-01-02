// Stream record counts and optionally keep a bounded 2D snapshot. Never follow image or XREF paths.
const limit = 32 * 1024 * 1024;
// Track standard entity types whose substitution can be invisible in the
// summary. Only fixed DXF names may enter the clipboard, never custom names.
const detail = new Set([
  "3DFACE", "3DSOLID", "ARC", "ATTDEF", "BODY", "CIRCLE", "DIMENSION", "ELLIPSE",
  "LEADER", "LINE", "LWPOLYLINE", "MESH", "MLINE", "MTEXT", "MULTILEADER",
  "POINT", "POLYLINE", "RAY", "REGION", "SHAPE", "SPLINE", "TEXT", "TRACE", "XLINE"
]);
export function inspect(bytes, types, snapshot) {
  let row, version, size = 0, vertices = 0;
  // Include skipped MTEXT at a shared insertion point. Omitting a formatted
  // neighbour must never turn the remaining label into a unique candidate.
  const anchors = new Map();
  const omitted = {encoding:0, markup:0, layout:0};
  if (snapshot) Object.assign(snapshot, {rows:[], limited:false});
  const fail = reason => { throw new Error(reason); };
  if (bytes.byteLength > limit) fail("large");
  const src = new TextDecoder().decode(bytes);
  if (/^AutoCAD Binary DXF/i.test(src) || src.includes("\0")) fail("binary");
  let offset = 0;
  function line(raw = false) {
    if (offset >= src.length) fail("invalid");
    const nl = src.indexOf("\n", offset);
    const end = nl < 0 ? src.length : nl;
    if (end - offset > 65536) fail("invalid");
    const value = src.slice(offset, end).replace(/\r$/, "");
    offset = end + 1;
    return raw ? value : value.trim();
  }
  const stats = {model:0, text:0, hatches:0, masks:0, solids:0, groups:0, images:0, inserts:0, units:null};
  let section = "", variable = "", record = "", paper = false;
  let entities = false, done = false;
  function finish() {
    if (section === "OBJECTS" && record === "GROUP") stats.groups++;
    if (section !== "ENTITIES" || paper || !record ||
        ["VERTEX", "SEQEND", "ATTRIB"].includes(record)) return;
    stats.model++;
    if (row) {
      const item = project(record, row);
      if (row.mtext) {
        if (!item) omitted[row.reason || "layout"]++;
        if (Number.isFinite(row[10]) && Number.isFinite(row[20])) {
          const key = rounded(row[10]) + "," + rounded(row[20]);
          if (anchors.has(key)) {
            const previous = anchors.get(key);
            if (previous) previous.overlap = true;
            if (item) item.overlap = true;
          } else if (anchors.size < 20000) anchors.set(key, item);
          // Beyond the index budget only exact matches are safe. A long
          // list of skipped labels must not disable comparison of other types.
          else if (item) item.overlap = true;
        }
      }
      if (item && !snapshot.limited) {
        size += row[1]?.length || 0;
        vertices += item.points.length;
        if (snapshot.rows.length >= 20000 || size > 1024 * 1024 || vertices > 100000) {
          snapshot.limited = true;
          snapshot.rows.length = 0;
        } else snapshot.rows.push(item);
      }
    }
    if (types && detail.has(record)) types[record] = (types[record] || 0) + 1;
    if (record === "TEXT" || record === "MTEXT") stats.text++;
    if (record === "HATCH") stats.hatches++;
    if (record === "SOLID") stats.solids++;
    if (record === "WIPEOUT") stats.masks++;
    if (record === "IMAGE") stats.images++;
    if (record === "INSERT") stats.inserts++;
  }
  while (offset < src.length) {
    const key = line();
    if (!key && !src.slice(offset).trim()) break;
    if (!/^\d{1,4}$/.test(key)) fail("invalid");
    const code = Number(key), value = line(code === 1 && (record === "TEXT" || record === "MTEXT"));
    if (code === 999) continue;
    if (done || (variable === "$INSUNITS" && code !== 70)) fail("invalid");
    if (section === "?") {
      if (code !== 2 || !/^[A-Z0-9_]+$/.test(value)) fail("invalid");
      section = value;
      if (section === "ENTITIES") {
        if (entities) fail("invalid");
        entities = true;
      }
    } else if (code === 0) {
      finish();
      variable = record = "";
      paper = false;
      if (value === "SECTION" && !section) section = "?";
      else if (value === "ENDSEC" && section) section = "";
      else if (value === "EOF" && !section) done = true;
      else if (!section || !value || ["EOF", "SECTION", "ENDSEC"].includes(value)) fail("invalid");
      else record = value;
      row = snapshot && !snapshot.limited && section === "ENTITIES" && supported.has(record) ? {} : null;
      if (row && record === "LWPOLYLINE") row.path = [];
      if (row && record === "HATCH") row.hatch = [];
      if (row && record === "MTEXT") {
        row.mtext = true;
        row.utf8 = version >= 1021;
      }
    } else if (section === "HEADER") {
      if (code === 9) variable = value;
      else if (variable === "$ACADVER") {
        version = version === undefined && code === 1 && /^AC[0-9]{4}$/.test(value) ? Number(value.slice(2)) : 0;
        variable = "";
      } else if (variable === "$INSUNITS" && code === 70) {
        if (!/^\d{1,5}$/.test(value)) fail("invalid");
        stats.units = Number(value);
        variable = "";
      }
    } else if (!section || (section === "ENTITIES" && !record)) fail("invalid");
    else if (section === "ENTITIES" && code === 67) {
      // A corrupt space flag must not make a paper entity look like model data.
      if (!/^\+?0*[01]$/.test(value)) fail("invalid");
      paper = Number(value) === 1;
    } else if (row) capture(row, code, value);
  }
  if (!done || !entities) fail("invalid");
  if (snapshot) Object.assign(snapshot, {units:stats.units, omitted, skipped:stats.model - snapshot.rows.length});
  return stats;
}

// Collect only flat model-space primitives. Unknown fields stay out of the
// projection. The inventory above remains available even after these limits.
const supported = new Set(["LINE", "CIRCLE", "TEXT", "MTEXT", "LWPOLYLINE", "SOLID", "HATCH"]);
// Keep the DXF type in reports, but never match a dot against a polygon,
// even if source tags are identical and a vertex lies on the dot's centre.
const family = r => r.layer || r.kind;
const pathKind = r => r.kind === "LWPOLYLINE" || r.kind === "SOLID" || r.layer === "SP_FILL";
const roundKind = r => r.kind === "CIRCLE" || r.layer === "SP_DOT";
// disk() in dxf.go writes one external edge path. Codes 10/20 also occur
// in the elevation and seed data, so never collect all XY pairs as centres.
const arcCodes = [72, 10, 20, 40, 50, 51, 73];
const tail = [97, 75, 76, 98];
const dotCodes = [91, 92, 93, ...arcCodes, ...arcCodes, ...tail];
const fillHeader = [91, 92, 72, 73, 93];
function hatchCode(row) {
  const data = row.hatch, i = data.length;
  if (i === 0) row.layer = row[8]?.toUpperCase();
  if (row.layer === "SP_DOT") return dotCodes[i];
  if (row.layer !== "SP_FILL") return;
  if (i < fillHeader.length) return fillHeader[i];
  const count = data[4], offset = i - fillHeader.length;
  if (!Number.isInteger(count) || count < 3 || count > 129) return;
  return offset < 2*count ? (offset % 2 ? 20 : 10) : tail[offset - 2*count];
}

function hatch(row) {
  const data = row.hatch;
  if (row[2] !== "SOLID" || row[70] !== 1 || row[71] !== 0 ||
      row[10] !== 0 || row[20] !== 0 || data[0] !== 1) return;
  const [refs, style, pattern, seeds] = data.slice(-tail.length);
  if (refs || seeds || ![0,1,2].includes(style) || pattern !== 1) return;
  if (row.layer === "SP_FILL") {
    // One closed polyline. Code 72 here is the bulge flag.
    const [, flags, bulge, closed, n] = data;
    if (![2,3].includes(flags) || bulge !== 0 || closed !== 1 ||
        data.length !== fillHeader.length + 2*n + tail.length) return;
    const points = [];
    for (let i = fillHeader.length; i < data.length - tail.length; i += 2) {
      points.push([rounded(data[i]), rounded(data[i+1])]);
    }
    // GDAL repeats the first XY at the end and omits the external bit.
    // Only discard a closing duplicate on this explicitly closed boundary.
    if (String(points[0]) === String(points.at(-1))) points.pop();
    if (points.length > 128 || new Set(points.map(String)).size < 3) return;
    return {points:canonical(points, true), props:[true]};
  }
  if (data.length !== dotCodes.length) return;
  const [, flags, edges, type, x, y, radius, start, end, ccw,
    type2, x2, y2, radius2, start2, end2, ccw2] = data;
  if (flags !== 1 || edges !== 2 || type !== 2 || type2 !== 2 ||
      rounded(x) !== rounded(x2) || rounded(y) !== rounded(y2) ||
      rounded(radius) <= 0 || rounded(radius) !== rounded(radius2)) return;
  // Two copies of the same semicircle are not a disk. A changed seam or
  // reversing both edges leaves the centre and radius unchanged.
  const angle = a => rounded((a % 360 + 360) % 360) % 360;
  if (![0,1].includes(ccw) || ccw !== ccw2 || angle(end - start) !== 180 ||
      angle(end2 - start2) !== 180 || angle(start2 - start) !== 180) return;
  return {points:[[rounded(x), rounded(y)]], props:[rounded(radius)]};
}
const fields = new Set([1, 8, 10, 11, 12, 13, 20, 21, 22, 23, 30, 31, 32, 33, 38, 39, 40,
  41, 42, 43, 50, 60, 70, 72, 73, 90, 210, 220, 230]);
// Single horizontal MTEXT only. In particular, group 71 is the attachment
// point, not TEXT alignment. Group 3 chunks, columns and direction vectors
// require a layout parser. Keep collecting XY even if the content is excluded.
const mtextCodes = new Set([1, 5, 6, 7, 8, 10, 20, 30, 40, 41, 42, 43, 50, 60,
  62, 71, 72, 100, 210, 220, 230, 330, 370, 410, 420]);

function plainMtext(row) {
  const raw = row[1];
  if (!raw || raw.length >= 250) return "markup";
  // Before R2007 only ASCII and explicit DXF escapes are unambiguous
  // without a verified legacy code page. Decode once, never strip formatting.
  if ((!row.utf8 && /[^\x00-\x7f]/.test(raw)) || raw.includes("\ufffd")) return "encoding";
  const text = raw.replace(/\\(?:~|U\+([0-9a-fA-F]{4}))/g,
    (_, hex) => hex ? String.fromCharCode(parseInt(hex, 16)) : "\u00a0");
  if (/[\\{}^\x00-\x1f\x7f-\x9f\u2028\u2029\ud800-\udfff\ufffd]|%%|%<|>%/u.test(text)) return "markup";
  row[1] = text;
}

function capture(row, code, value) {
  if (row.mtext && !mtextCodes.has(code)) {
    row.reason = code === 3 ? "markup" : "layout";
    return;
  }
  // SPLAN8 offsets distinguish repeated symbols on a resave. Handles do not.
  if (code === 1001) row.source = value === "SPLAN8" ? [] : null;
  else if (row.source && code >= 1000 && row.source.length < 4) {
    row.source.push(value.length <= 64 ? [code, value] : null);
  }
  if (row.bad && !(row.mtext && (code === 10 || code === 20))) return;
  const boundary = row.hatch && code < 1000 && (code === 91 || row.hatch.length);
  if (boundary) {
    // Strict, bounded grammar. Reject extra loops, seeds, gradients or
    // partial edges instead of allocating from a count supplied by a DXF.
    if (code !== hatchCode(row)) { row.bad = true; return; }
  } else if (row.hatch && ((code >= 72 && code <= 99) || (code >= 450 && code <= 470) ||
             (code >= 40 && code <= 53))) {
    // Edge, pattern and gradient data cannot precede the path count.
    row.bad = true;
    return;
  } else if (!fields.has(code) && !(row.hatch && (code === 2 || code === 71)) &&
             !(row.mtext && code === 71)) return;
  if ((!boundary && code in row) || value.length > (code === 1 ? 2048 : 256)) {
    row.bad = true;
  } else if (code === 1 || code === 2 || code === 8) row[code] = value;
  else if (/^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(value) &&
           Math.abs(Number(value)) <= 1e9) {
    const n = Number(value);
    if (boundary) row.hatch.push(n);
    else if (row.path && (code === 10 || code === 20)) {
      // Do not preallocate from a declared vertex count. Require complete XY pairs.
      if (row.path.length >= 256 || code !== (row.path.length % 2 ? 20 : 10)) row.bad = true;
      else row.path.push(rounded(n));
    } else if (row.path && code >= 40 && code <= 43) {
      // Variable and constant widths and bulged segments are not plain lines.
      if (n !== 0) row.bad = true;
    } else row[code] = n;
  } else row.bad = true;
}

// Millionth of one drawing unit. Round off text serialization noise only.
const rounded = n => Math.round(n * 1e6) / 1e6;
function project(kind, row) {
  if (row.bad || row[60] || row[8]?.toUpperCase() === "SP_HIDDEN" ||
      row[30] || row[31] || row[32] || row[33] || row[38] || row[39] || row[210] || row[220] || (row[230] ?? 1) !== 1) return;
  const source = row.source;
  const id = source?.length === 4 && source[0]?.[0] === 1071 && source[1]?.[0] === 1070 &&
    source[2]?.[0] === 1000 && [1070,1071].includes(source[3]?.[0]) ? JSON.stringify(source) : "";
  if (kind === "HATCH") {
    const shape = hatch(row);
    return shape && {kind, layer:row.layer, ...shape, id};
  }
  const point = code => [row[code], row[code + 10]].map(rounded);
  let points = [point(10)], props = [];
  if (kind === "LWPOLYLINE") {
    const flags = row[70] ?? 0;
    if (![0, 1, 128, 129].includes(flags) || !Number.isInteger(row[90]) ||
        row[90] < 2 || row.path.length !== 2 * row[90]) return;
    props = [Boolean(flags & 1)];
    points = [];
    for (let i = 0; i < row.path.length; i += 2) points.push(row.path.slice(i, i+2));
  } else if (kind === "SOLID") {
    // DXF stores SOLID vertices in strip order. A triangle repeats the third vertex.
    points = [point(10), point(11), point(13), point(12)];
    if (String(points[2]) === String(points[3])) points.pop();
    props = [true];
  } else if (kind === "LINE") {
    points.push(point(11));
    // Direction alone makes no difference to the endpoints of a segment.
    points.sort((a,b) => a[0] - b[0] || a[1] - b[1]);
  } else if (kind === "CIRCLE") {
    if (!(row[40] > 0)) return;
    props = [rounded(row[40])];
  } else if (row.mtext) {
    if (row.reason || !(rounded(row[40]) > 0) || row[41] || row[50] ||
        !Number.isInteger(row[71]) || row[71] < 1 || row[71] > 9 ||
        (row[72] ?? 1) !== 1) return;
    row.reason = plainMtext(row);
    if (row.reason) return;
    props = [row[1], rounded(row[40]), 0, row[71], 0];
  } else {
    if (row[1] === undefined || row[1].includes("\ufffd") || !(row[40] > 0)) return;
    const h = row[72] || 0, v = row[73] || 0;
    if (![0,1,2,3,4,5].includes(h) || ![0,1,2,3].includes(v)) return;
    // Aligned and Fit use both endpoints. Other justified text relies on
    // the second alignment point, not the CAD-recomputed insertion point.
    if (h === 3 || h === 5) points.push(point(11));
    else if (h || v) points = [point(11)];
    props = [row[1], rounded(row[40]), rounded(((row[50] || 0) % 360 + 360) % 360) % 360, h, v];
  }
  if (!points.every(p => p.every(Number.isFinite))) return;
  if (kind === "LWPOLYLINE" || kind === "SOLID") {
    if (new Set(points.map(String)).size < (props[0] ? 3 : 2)) return;
    points = canonical(points, props[0]);
  }
  return {kind, points, props, id};
}

// Open paths may reverse. Closed paths may also start on any vertex. Preserve
// adjacency (sorting all vertices would hide a changed route through the same points).
function canonical(points, closed) {
  const order = (a,b) => a[0] - b[0] || a[1] - b[1];
  let best = points;
  for (const path of [points, [...points].reverse()]) {
    for (let i = 0; i < (closed ? path.length : 1); i++) {
      for (let j = 0; j < path.length; j++) {
        const diff = order(path[(i+j) % path.length], best[j]);
        if (diff < 0) best = path.slice(i).concat(path.slice(0,i));
        if (diff) break;
      }
    }
  }
  return best;
}

// A moved vertex can become the new first point. Try legal alignments and
// report the largest displacement in the best one, limited to 12 display rows.
function pathChange(before, after) {
  const points = before.points, n = points.length, closed = before.props[0];
  if (n !== after.points.length || closed !== after.props[0]) return {};
  let best = Infinity, focus;
  for (const path of [after.points, [...after.points].reverse()]) {
    for (let i = 0; i < (closed ? n : 1); i++) {
      let worst = -1, pair;
      for (let j = 0; j < n; j++) {
        const p = points[j], q = path[(i+j) % n];
        const shift = Math.hypot(p[0] - q[0], p[1] - q[1]);
        if (shift > worst) { worst = shift; pair = [p,q]; }
        if (worst >= best) break;
      }
      if (worst < best) { best = worst; focus = pair; }
    }
  }
  return {moved:rounded(best), focus};
}

function movement(a, b) {
  const dist = (p,q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
  const [p,q] = a.points, [r,s] = b.points;
  if (!q || !s) return dist(p,r);
  const forward = Math.max(dist(p,r), dist(q,s));
  return a.kind === "LINE" ? Math.min(forward, Math.max(dist(p,s), dist(q,r))) : forward;
}

// Cancel equal records as a multiset, then require a unique candidate in
// both directions. Never turn a stack of overlapping labels into arbitrary pairs.
export function compareContent(left, right) {
  const result = {changes:0, items:[], paired:0, ambiguous:0,
    skipped:[left.skipped, right.skipped], limited:left.limited || right.limited,
    units:left.units, incompatible:!left.units || left.units !== right.units};
  if (result.incompatible || result.limited) return result;
  result.omitted = [left.omitted, right.omitted];
  const a = new Set(left.rows), b = new Set(right.rows);
  function index(rows, key, duplicates = false) {
    const map = new Map();
    for (const row of rows) {
      const k = key(row);
      if (!k) continue;
      if (!map.has(k)) map.set(k, []);
      const bin = map.get(k);
      if (duplicates || bin.length < 2) bin.push(row);
    }
    return map;
  }
  const exact = r => JSON.stringify([family(r), r.points, r.props]);
  const pool = index(b, exact, true);
  for (const row of a) {
    const same = pool.get(exact(row))?.pop();
    if (!same) continue;
    a.delete(row);
    b.delete(same);
    result.paired++;
  }
  function pair(key, compatible) {
    const first = index(a, key), second = index(b, key);
    for (const [k, group] of first) {
      const other = second.get(k);
      if (group.length !== 1 || other?.length !== 1) continue;
      const before = group[0], after = other[0];
      if (compatible && !compatible(before, after)) continue;
      a.delete(before);
      b.delete(after);
      result.paired++;
      result.changes++;
      if (result.items.length < 12) {
        const delta = pathKind(before) ? pathChange(before, after) : {moved:rounded(movement(before, after))};
        result.items.push({before, after, ...delta});
      }
    }
  }
  // Prefer consistent source metadata, then landmarks surviving XDATA removal.
  // An offset is local to a particular export. Do not pair an unrelated
  // drawing by its offset alone. Require a shared geometric or text cue.
  pair(r => r.id && family(r) + r.id, (x,y) => {
    const vertices = new Set(x.points.map(String));
    return y.points.some(p => vertices.has(String(p))) ||
      ((roundKind(x) || x.kind === "TEXT") && x.props[0] === y.props[0]);
  });
  pair(r => r.kind === "TEXT" && r.kind + r.points[0]);
  // Do not infer moves or TEXT↔MTEXT conversion. A competing label at
  // another position can mean two identifiers swapped places.
  const mtext = r => r.kind === "MTEXT" && r.props[0];
  const namesA = index(a, mtext), namesB = index(b, mtext);
  pair(r => r.kind === "MTEXT" && !r.overlap && r.kind + r.points[0],
    (x,y) => x.props[0] === y.props[0] || (!namesA.has(y.props[0]) && !namesB.has(x.props[0])));
  // Without source tags use shared vertices, rejecting contradictory matches.
  // A crowded junction never expands into a product of candidate pairs.
  const anchors = new Map();
  for (const rows of [a,b]) for (const r of rows) if (pathKind(r)) {
    const side = rows === a ? 0 : 1;
    for (const p of r.points) {
      const k = r.kind + p;
      if (!anchors.has(k)) anchors.set(k, [null,null]);
      const slot = anchors.get(k);
      if (slot[side] !== r) slot[side] = slot[side] === null ? r : false;
    }
  }
  pair(r => {
    if (!pathKind(r)) return;
    const keys = new Set();
    let candidate;
    for (const p of r.points) {
      const k = r.kind + p;
      const [left,right] = anchors.get(k);
      if (!left || !right) continue;
      const other = left === r ? right : left;
      if (candidate && candidate !== other) return;
      candidate = other;
      keys.add(k);
    }
    if (keys.size >= 2 || (keys.size === 1 && r.points.length === 2)) return [...keys].sort()[0];
  });
  pair(r => r.kind === "TEXT" && r.props[0]);
  // Without source tags a changed radius at a fixed centre can also look
  // like a move along an axis. Check all three cues on the same unmatched
  // set. Filtering out a conflict must not make a neighbour look unique.
  const cues = [
    r => r.points[0],
    r => r.props[0] + "/" + r.points[0][0],
    r => r.props[0] + "/" + r.points[0][1]
  ].map((cue,i) => {
    const key = r => roundKind(r) && r.kind + "/" + i + "/" + cue(r);
    return {key, first:index(a,key), second:index(b,key)};
  });
  pair(r => {
    if (!roundKind(r)) return;
    let hit;
    for (const {key, first, second} of cues) {
      const k = key(r), left = first.get(k), right = second.get(k);
      if (!left || !right) continue;
      if (hit || left.length !== 1 || right.length !== 1) return;
      hit = k;
    }
    return hit;
  });
  // Index a line by its unchanged endpoint, regardless of drawing direction.
  const ends = new Map();
  for (const rows of [a,b]) for (const r of rows) if (r.kind === "LINE") {
    for (const p of r.points) {
      const k = String(p);
      if (!ends.has(k)) ends.set(k, [0,0]);
      ends.get(k)[rows === a ? 0 : 1]++;
    }
  }
  pair(r => {
    if (r.kind !== "LINE") return;
    const keys = r.points.map(String).filter(k => ends.get(k).every(n => n === 1));
    if (keys.length === 1) return keys[0];
  });
  result.unmatched = [a.size, b.size];
  for (const kind of new Set(Array.from(a, family))) {
    const count = rows => Array.from(rows).filter(row => family(row) === kind).length;
    result.ambiguous += Math.min(count(a), count(b));
  }
  return result;
}

if (typeof WorkerGlobalScope !== "undefined" && self instanceof WorkerGlobalScope) {
  self.onmessage = async ({data:{file, baseline}}) => {
    if (file.size > limit) return self.postMessage({error:"large"});
    try {
      const types = {}, snapshot = {};
      const stats = inspect(await file.arrayBuffer(), types, snapshot);
      self.postMessage(baseline ? {stats, types, delta:compareContent(baseline, snapshot)} :
        {stats, types, snapshot});
    } catch (err) {
      self.postMessage({error:["binary", "large", "invalid"].includes(err.message) ? err.message : "failed"});
    }
  };
}
