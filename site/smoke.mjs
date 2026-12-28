// Run after site/build.py with Node 24. All inputs come from the built site.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { crc32, inflateRawSync } from "node:zlib";

const root = new URL("../build/pages/", import.meta.url);
const read = name => readFileSync(new URL(name, root));
const base = "https://aleksandrgapeev824.github.io/splan2dxf/";
const routes = { en: "", ru: "ru/", de: "de/" };
const sitemap = read("sitemap.xml").toString();
const entries = sitemap.match(/<url>[\s\S]*?<\/url>/g) ?? [];
assert.equal(entries.length, 3);

for (const [lang, path] of Object.entries(routes)) {
  const page = read(path + "index.html").toString();
  const url = base + path;
  const entry = entries.find(item => item.includes(`<loc>${url}</loc>`));
  assert.ok(entry, `Missing sitemap entry for ${url}`);
  for (const tag of [
    `<html lang="${lang}">`, `rel="canonical" href="${url}"`,
    `property="og:url" content="${url}"`, `property="og:image" content="${base}social.png"`,
  ]) assert.ok(page.includes(tag), `Missing ${tag} in ${lang}`);

  for (const label of ["feedback", "failure", "share", "share-status"]) {
    assert.equal(page.split('id="' + label + '"').length, 2);
  }
  for (const path of ["issues/new?template=compatibility.yml", "discussions/categories/ideas",
    "issues/new?template=bug.yml", "discussions/categories/q-a"]) {
    assert.ok(page.includes('href="https://github.com/aleksandrgapeev824/splan2dxf/' + path + '"'));
  }
  assert.match(page, /<title>[^<]*DXF[^<]*<\/title>/i);
  assert.match(page, /<meta name="description" content="[^"]+">/);
  for (const [key, target] of Object.entries({ ...routes, "x-default": "" })) {
    const link = `rel="alternate" hreflang="${key}" href="${base}${target}"`;
    assert.ok(page.includes(link) && entry.includes(link), `Missing ${key} alternate for ${lang}`);
  }

  const json = page.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)?.[1];
  assert.ok(json, `Missing structured data in ${lang}`);
  const app = JSON.parse(json);
  assert.equal(app["@type"], "SoftwareApplication");
  assert.equal(app.url, url);
  assert.equal(app.inLanguage, lang);
  const digest = createHash("sha256").update(json).digest("base64");
  assert.ok(page.includes(`'sha256-${digest}'`), `Stale JSON-LD policy hash in ${lang}`);
}
console.log("PASS  English, Russian and German pages, metadata and sitemap");

await import(new URL("wasm_exec.js", root));
const go = new globalThis.Go();
const { instance } = await WebAssembly.instantiate(read("converter.wasm"), go.importObject);
void go.run(instance); // main registers a synchronous callback and then waits.
const convert = globalThis.splanConvert;
assert.equal(typeof convert, "function");

const input = read("demo.spl8");
function entities(bytes) {
  // File GUIDs and timestamps outside the ENTITIES section vary on every export.
  const text = Buffer.from(bytes).toString("utf8").replaceAll("\r\n", "\n");
  assert.ok(text.trimEnd().endsWith("\nEOF"), "DXF is incomplete");
  const body = text.match(/\nENTITIES\n([\s\S]*?)\n  0\nENDSEC\n/)?.[1];
  assert.ok(body, "Missing DXF entities");
  return body;
}
const expected = entities(read("demo.dxf"));
function checkResult(result, ext, count) {
  assert.ifError(result.error);
  assert.ok(result.data instanceof Uint8Array);
  assert.equal(result.ext, ext);
  assert.equal(result.sheets, count);
  assert.equal(result.texts, 8 * count);
  assert.equal(result.objects, 26 * count);
  assert.deepEqual(result.warnings, []);
}
const single = convert(input, "en");
checkResult(single, "dxf", 1);
assert.ok(entities(single.data) === expected, "Unexpected DXF entities in demo");
console.log("PASS  WebAssembly demo matches the reference DXF, 26 entities and 8 labels");

// Skip the SPLAN80 header, two counted UTF-16 strings and one reserved int.
// The sheet field stores the last zero-based index. Duplicate the complete page.
let offset = 17;
for (let i = 0; i < 2; i++) offset += 4 + 2 * input.readInt32LE(offset);
offset += 4;
assert.equal(input.readInt32LE(offset), 0);
const sheet = input.subarray(offset + 4);
const pair = Buffer.concat([input, sheet]);
pair.writeInt32LE(1, offset);
const multi = convert(pair, "ru");
checkResult(multi, "zip", 2);

// Only the small, deflated, comment-free ZIP produced by the demo is expected.
// Go streams entries, so read lengths and CRCs from the central directory.
const zip = Buffer.from(multi.data);
const end = zip.length - 22;
assert.equal(zip.readUInt32LE(end), 0x06054b50);
assert.equal(zip.readUInt16LE(end + 10), 2);
let at = zip.readUInt32LE(end + 16);
for (const name of ["Sheet_001.dxf", "Sheet_002.dxf"]) {
  assert.equal(zip.readUInt32LE(at), 0x02014b50);
  assert.equal(zip.readUInt16LE(at + 10), 8);
  const nameEnd = at + 46 + zip.readUInt16LE(at + 28);
  assert.equal(zip.toString("utf8", at + 46, nameEnd), name);
  const local = zip.readUInt32LE(at + 42);
  assert.equal(zip.readUInt32LE(local), 0x04034b50);
  const start = local + 30 + zip.readUInt16LE(local + 26) + zip.readUInt16LE(local + 28);
  const data = inflateRawSync(zip.subarray(start, start + zip.readUInt32LE(at + 20)));
  assert.equal(data.length, zip.readUInt32LE(at + 24));
  assert.equal(crc32(data), zip.readUInt32LE(at + 16));
  // Metadata 1071 records the original byte position of each object.
  const shift = name === "Sheet_002.dxf" ? sheet.length : 0;
  const reference = expected.replace(/(1001\nSPLAN8\n1071\n)(\d+)/g,
    (_, prefix, pos) => prefix + (Number(pos) + shift));
  assert.ok(entities(data) === reference, `Unexpected DXF entities in ${name}`);
  at = nameEnd + zip.readUInt16LE(at + 30) + zip.readUInt16LE(at + 32);
}
assert.equal(at, end);
console.log("PASS  Two-sheet ZIP contains two valid DXF copies");

function rejected(data, lang, pattern) {
  const result = convert(data, lang);
  assert.deepEqual(Object.keys(result), ["error"]);
  assert.match(result.error, pattern);
}
rejected(Buffer.from("not a drawing"), "ru", /[а-я].*SPLAN80/i);
rejected(pair.subarray(0, -1), "en", /Sheet 2/i);
rejected(new Uint8Array((16 << 20) + 1), "en", /16 MiB/);
pair.writeInt32LE(100, offset);
rejected(pair, "en", /101.*100/);
console.log("PASS  Invalid input, damaged second sheet, size and sheet limits");
