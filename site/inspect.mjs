// A record inventory, not a geometry parser. Never follow image or XREF paths.
// Keep one record at a time, even for DXFs with millions of short lines.
const limit = 32 * 1024 * 1024;
export function inspect(bytes) {
  const fail = reason => { throw new Error(reason); };
  if (bytes.byteLength > limit) fail("large");
  const src = new TextDecoder().decode(bytes);
  if (/^AutoCAD Binary DXF/i.test(src) || src.includes("\0")) fail("binary");
  let offset = 0;
  function line() {
    if (offset >= src.length) fail("invalid");
    const nl = src.indexOf("\n", offset);
    const end = nl < 0 ? src.length : nl;
    if (end - offset > 65536) fail("invalid");
    const value = src.slice(offset, end).trim();
    offset = end + 1;
    return value;
  }
  const stats = {model:0, text:0, hatches:0, masks:0, solids:0, groups:0, images:0, inserts:0, units:null};
  let section = "", variable = "", record = "", paper = false;
  let entities = false, done = false;
  function finish() {
    if (section === "OBJECTS" && record === "GROUP") stats.groups++;
    if (section !== "ENTITIES" || paper || !record ||
        ["VERTEX", "SEQEND", "ATTRIB"].includes(record)) return;
    stats.model++;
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
    const code = Number(key), value = line();
    if (code === 999) continue;
    if (done) fail("invalid");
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
    } else if (section === "HEADER") {
      if (code === 9) variable = value;
      else if (variable === "$INSUNITS" && code === 70) {
        if (!/^\d{1,5}$/.test(value)) fail("invalid");
        stats.units = Number(value);
        variable = "";
      }
    } else if (!section || (section === "ENTITIES" && !record)) fail("invalid");
    else if (section === "ENTITIES" && code === 67 && Number(value) === 1) paper = true;
  }
  if (!done || !entities) fail("invalid");
  return stats;
}

if (typeof WorkerGlobalScope !== "undefined" && self instanceof WorkerGlobalScope) {
  self.onmessage = async ({data}) => {
    if (data.size > limit) return self.postMessage({error:"large"});
    try {
      self.postMessage({stats:inspect(await data.arrayBuffer())});
    } catch (err) {
      self.postMessage({error:["binary", "large", "invalid"].includes(err.message) ? err.message : "failed"});
    }
  };
}
