// Optional, run from the repository root. Only these tests need the npm modules.
// npm install --prefix build/interop --ignore-scripts --no-audit --no-fund autocad-dxf@1.5.0 dxf-parser@1.1.2 dxf@5.3.1
// node verification/interop.mjs [freshly-converted-demo.dxf]
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";

const load = createRequire(resolve("build/interop/package.json"));
const Entities = load("autocad-dxf");
const DxfParser = load("dxf-parser");
const dxf = load("dxf");

const source = readFileSync(process.argv[2] || "examples/demo.dxf", "utf8");
const asaye = new Entities(source, 1e-5);
const gds = new DxfParser().parseSync(source);
const sky = dxf.parseString(source);
assert.equal(asaye.headers.insertion_units, "Millimeters");
assert.equal(gds.header.$INSUNITS, 4);
assert.equal(sky.header.insUnits, 4);
assert.deepEqual(sky.header.extMin, { x: 0, y: 0, z: 0 });
assert.deepEqual(sky.header.extMax, { x: 160, y: 80, z: 0 });

// This particular fixture has only two VIEWPORTs in paper space.
const model = asaye.entities.filter(e => e.etype !== "VIEWPORT");
assert.equal(asaye.entities.length - model.length, 2);
assert.equal(model.length, 26);
function counts(key) {
  const result = {};
  for (const e of model) result[e[key]] = (result[e[key]] || 0) + 1;
  return result;
}
assert.deepEqual(counts("layer"), { SP_WIRE: 8, SP_SHAPE: 6, SP_TEXT: 8, SP_FILL: 2, SP_MARK: 2 });
assert.deepEqual(counts("etype"), { LINE: 6, LWPOLYLINE: 4, CIRCLE: 4, TEXT: 8, HATCH: 2, SOLID: 2 });
const labels = model.filter(e => e.etype === "TEXT").map(e => e.raw_text);
assert.deepEqual(labels.sort(), ["+5 В", "GND", "S1", "Ключ", "R1", "330 Ω", "VD1", "Красный"].sort());

// Compare by handle. The two parsers can enumerate records in different orders.
const byID = new Map(model.map(e => [String(e.id), e]));
assert.equal(byID.size, model.length);
function omittedTypes(entities, textField) {
  const other = new Map(entities.map(e => [e.handle, e]));
  assert.equal(other.size, entities.length);
  for (const [id, e] of other) {
    const a = byID.get(id);
    assert.ok(a, "Unexpected entity " + id);
    assert.equal(e.type, a.etype);
    assert.equal(e.layer, a.layer);
    if (e.type === "TEXT") assert.equal(e[textField], a.raw_text);
  }
  return model.filter(e => !other.has(String(e.id))).map(e => e.etype);
}
const skyModel = sky.entities.filter(e => e.type !== "VIEWPORT");
assert.equal(sky.entities.length - skyModel.length, 2);
assert.deepEqual(omittedTypes(skyModel, "string"), []);
// dxf-parser 1.1.2 has no default HATCH reader. Detect any other losses.
assert.deepEqual(omittedTypes(gds.entities, "text"), ["HATCH", "HATCH"]);

const groups = asaye.objects.filter(o => o.otype === "GROUP");
const groupIDs = groups.map(g => g.entity_handles.map(String));
assert.deepEqual(groupIDs.map(ids => ids.length).sort(), [4, 5, 9]);
assert.equal(new Set(groupIDs.flat()).size, 18);
for (const [index, ids] of groupIDs.entries()) {
  for (const id of ids) {
    const refs = byID.get(id)?.ref_id.map(String);
    assert.ok(refs?.includes(String(groups[index].id)), "Broken group link " + id);
  }
}

function checkTerminals(circles) {
  const pair = circles.filter(p => Math.abs(p.x - 14) < 1e-6).sort((a, b) => a.y - b.y);
  assert.equal(pair.length, 2);
  const [a, b] = pair;
  assert.ok(Math.abs(a.y - 20) < 1e-6 && Math.abs(b.y - 54) < 1e-6);
  assert.ok(Math.abs(Math.hypot(a.x - b.x, a.y - b.y) - 34) < 1e-6);
}
checkTerminals(model.filter(e => e.etype === "CIRCLE"));
checkTerminals(gds.entities.filter(e => e.type === "CIRCLE").map(e => e.center));
checkTerminals(skyModel.filter(e => e.type === "CIRCLE"));
const svg = dxf.toSVG(sky);
assert.match(svg, /<circle\b/);
console.log("Pass: 8 TEXT and 34 mm in all three readers. autocad-dxf: 26 model entities, 3 groups.");
console.log("dxf-parser: 24 entities, 2 HATCH skipped. dxf: 26 entities, SVG <text> count:", (svg.match(/<text\b/g) || []).length);

// verification/interop.py supplies ezdxf model-space handles for the fresh fixtures.
if (process.argv[3] === "--fixtures") {
  const {"indicator.dxf": a4, ...others} = JSON.parse(readFileSync(0, "utf8"));
  const fixtures = Object.entries(others);
  assert.equal(Object.keys(a4).length, 162);
  assert.equal(Object.values(a4).filter(([type]) => type === "TEXT").length, 66);
  assert.equal(fixtures.length, 24);
  for (const [name, parse, skipped, trims] of [
    ["autocad-dxf", s => new Entities(s, 1e-5).entities, {}, true],
    ["dxf-parser", s => new DxfParser().parseSync(s).entities, { HATCH: 8, WIPEOUT: 7, IMAGE: 2 }, true],
    ["dxf", s => dxf.parseString(s).entities, { WIPEOUT: 7, IMAGE: 2 }, false],
  ]) {
    function verify(files, count, expectedMisses, expectedTrims) {
      const missing = {};
      let total = 0, found = 0, trimmed = 0;
      for (const [file, records] of files) {
        const entries = parse(readFileSync(resolve(dirname(process.argv[2]), file), "utf8"));
        const model = entries.filter(e => (e.etype ?? e.type) !== "VIEWPORT");
        const byHandle = new Map(model.map(e => [String(e.id ?? e.handle), e]));
        assert.equal(byHandle.size, model.length, file);
        for (const [handle, [type, layer, label]] of Object.entries(records)) {
          total++;
          const e = byHandle.get(handle);
          if (!e) {
            missing[type] = (missing[type] ?? 0) + 1;
            continue;
          }
          found++;
          byHandle.delete(handle);
          assert.equal(e.etype ?? e.type, type, file);
          assert.equal(e.layer, layer, file);
          if (type === "TEXT") {
            const raw = e.raw_text ?? e.text ?? e.string;
            assert.equal(raw, trims ? label.trim() : label, file);
            if (raw !== label) trimmed++;
          }
        }
        assert.equal(byHandle.size, 0, file);
      }
      assert.equal(total, count);
      assert.deepEqual(missing, expectedMisses);
      assert.equal(trimmed, expectedTrims);
      console.log(name, found + "/" + total, "records, omitted", missing, "trimmed labels", trimmed);
    }
    verify(fixtures, 158, skipped, trims ? 1 : 0);
    verify([["indicator.dxf", a4]], 162, skipped.HATCH ? {HATCH: 4} : {}, 0);
  }
}
