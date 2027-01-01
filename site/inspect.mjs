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
  let row, size = 0;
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
      if (item) {
        size += row[1]?.length || 0;
        if (snapshot.rows.length >= 20000 || size > 1024 * 1024) {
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
    const code = Number(key), value = line(code === 1 && record === "TEXT");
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
    } else if (section === "HEADER") {
      if (code === 9) variable = value;
      else if (variable === "$INSUNITS" && code === 70) {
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
  if (snapshot) Object.assign(snapshot, {units:stats.units, skipped:stats.model - snapshot.rows.length});
  return stats;
}

// Collect only flat model-space primitives. Unknown fields stay out of the
// projection. The inventory above remains available even after these limits.
const supported = new Set(["LINE", "CIRCLE", "TEXT"]);
const fields = new Set([1, 8, 10, 11, 20, 21, 30, 31, 39, 40, 50, 60, 72, 73, 210, 220, 230]);
function capture(row, code, value) {
  // SPLAN8 offsets distinguish repeated symbols on a resave. Handles do not.
  if (code === 1001) row.source = value === "SPLAN8" ? [] : null;
  else if (row.source && code >= 1000 && row.source.length < 4) {
    row.source.push(value.length <= 64 ? [code, value] : null);
  }
  if (!fields.has(code) || row.bad) return;
  if (code in row || value.length > (code === 1 ? 2048 : 256)) row.bad = true;
  else if (code === 1 || code === 8) row[code] = value;
  else if (/^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(value) &&
           Math.abs(Number(value)) <= 1e9) row[code] = Number(value);
  else row.bad = true;
}

// Millionth of one drawing unit. Round off text serialization noise only.
const rounded = n => Math.round(n * 1e6) / 1e6;
function project(kind, row) {
  if (row.bad || row[60] || row[8]?.toUpperCase() === "SP_HIDDEN" ||
      row[30] || row[31] || row[39] || row[210] || row[220] || (row[230] ?? 1) !== 1) return;
  const source = row.source;
  const id = source?.length === 4 && source[0]?.[0] === 1071 && source[1]?.[0] === 1070 &&
    source[2]?.[0] === 1000 && [1070,1071].includes(source[3]?.[0]) ? JSON.stringify(source) : "";
  const point = code => [row[code], row[code + 10]].map(rounded);
  let points = [point(10)], props = [];
  if (kind === "LINE") {
    points.push(point(11));
    // Direction alone makes no difference to the endpoints of a segment.
    points.sort((a,b) => a[0] - b[0] || a[1] - b[1]);
  } else if (kind === "CIRCLE") {
    if (!(row[40] > 0)) return;
    props = [rounded(row[40])];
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
  return {kind, points, props, id};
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
  const exact = r => JSON.stringify([r.kind, r.points, r.props]);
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
      if (result.items.length < 12) result.items.push({before, after, moved:rounded(movement(before, after))});
    }
  }
  // Prefer consistent source metadata, then landmarks surviving XDATA removal.
  // An offset is local to a particular export. Do not pair an unrelated
  // drawing by its offset alone. Require a shared geometric or text cue.
  pair(r => r.id && r.kind + r.id, (x,y) =>
    x.points.some(p => y.points.some(q => String(p) === String(q))) ||
    (x.kind !== "LINE" && x.props[0] === y.props[0]));
  pair(r => r.kind !== "LINE" && r.kind + r.points[0]);
  pair(r => r.kind === "TEXT" && r.props[0]);
  // A terminal may move along one axis after all source tags were lost.
  // Match on radius and the fixed coordinate only if there is a single
  // candidate on both sides. Check both axes for conflicting candidates.
  const axes = [0,1].map(i => {
    const key = r => r.kind === "CIRCLE" && r.props[0] + "/" + r.points[0][i];
    return {key, first:index(a,key), second:index(b,key)};
  });
  pair(r => {
    if (r.kind !== "CIRCLE") return;
    const hits = axes.filter(({key, first, second}) =>
      first.get(key(r))?.length && second.get(key(r))?.length);
    if (hits.length === 1) return axes.indexOf(hits[0]) + "/" + hits[0].key(r);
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
  for (const kind of supported) {
    const count = rows => Array.from(rows).filter(row => row.kind === kind).length;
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
