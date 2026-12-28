// Offline UI checks with browser APIs stubbed. smoke.mjs exercises the real WASM.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const read = name => readFileSync(new URL(name, import.meta.url), "utf8");
const base = "https://example.test/splan2dxf/";
const engine = "abcdef012345";
const events = {};
class Element {
  children = [];
  dataset = {};
  classList = {toggle() {}, remove() {}};
  focus() {}
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  set textContent(s) { this.text = s; this.children = []; }
  get textContent() { return this.text; }
}
const ids = "convert file choose demo status feedback failure previous share share-status";
const ui = Object.fromEntries(ids.split(" ").map(id => [id, new Element()]));
const keys = "invalid size empty legacy signature busy failed timeout download previous done zip sheets objects texts";
ui.convert.dataset.engine = engine;
ui.convert.dataset.messages = JSON.stringify(Object.fromEntries(keys.split(" ").map(k => [k, k])));
ui.previous.hidden = true;
const document = {
  currentScript: {src: base + "app.js?v=other"}, documentElement: {lang: "ru"},
  getElementById: id => ui[id], createElement: () => new Element(),
  addEventListener: (name, fn) => { events[name] = fn; },
};
const urls = [], revoked = [], workers = [];
class TestURL extends URL {
  static createObjectURL(blob) { return "blob:test-" + urls.push(blob); }
  static revokeObjectURL(url) { revoked.push(url); }
}
let result;
class Worker {
  constructor(url) { workers.push(url.href); }
  postMessage({buffer, lang}) {
    assert.equal(lang, "ru");
    assert.ok(buffer.byteLength > 0);
    this.onmessage({data: result});
  }
  terminate() {}
}
runInNewContext(read("app.js"), {document, Worker, URL: TestURL, Blob, setTimeout, clearTimeout});
const file = (name, data = "\x07SPLAN80") => new File([data], name);
const drop = (...files) => events.drop({dataTransfer: {types: ["Files"], files}, preventDefault() {}});
let readLarge = false;
for (const [label, ...inputs] of [
  ["invalid"], ["invalid", file("a.spl8"), file("b.spl8")], ["invalid", file("a.txt")],
  ["legacy", file("A.SPL")], ["legacy", file("b.sPl7")], ["legacy", file("old.spl8", "\x07SPLAN70")],
  ["empty", file("blank.spl8", "")], ["signature", file("short.spl8", "s")],
  ["signature", file("renamed.spl8", "Not sPlan")],
  ["size", {name: "large.spl8", size: (16 << 20) + 1, arrayBuffer() { readLarge = true; }}],
]) {
  await drop(...inputs);
  assert.equal(ui.status.textContent, label);
  assert.equal(ui.failure.hidden, false);
  assert.equal(ui.choose.disabled, false);
}
assert.equal(readLarge, false);
assert.equal(workers.length, 0);
console.log("PASS  Invalid selections do not start the engine");

const output = ext => ({ext, data: Uint8Array.of(1), sheets: 1, texts: 2, objects: 3, warnings: []});
ui.file.files = [file("Плата <A&B>.SPL8")];
result = output("dxf");
await ui.file.onchange();
const link = ui.status.children[1];
assert.equal(link.download, "Плата <A&B>.dxf");
assert.equal(link.textContent, "download Плата <A&B>.dxf ↓");
assert.equal(ui.feedback.hidden, false);
await drop(file("bad.spl8", ""));
for (const error of [{error: "Sheet 2"}, {failed: true}]) {
  assert.equal(ui.previous.hidden, false);
  assert.equal(ui.previous.children[0], link);
  assert.equal(link.textContent, "previous Плата <A&B>.dxf ↓");
  result = error;
  await drop(file("next.spl8"));
  assert.equal(ui.status.textContent, error.error || "failed");
  assert.deepEqual(revoked, []);
}
result = output("zip");
const maxSize = new Uint8Array(16 << 20);
maxSize.set(new TextEncoder().encode("\x07SPLAN80"));
await drop(file("next.spl8", maxSize));
assert.deepEqual(revoked, [link.href]);
assert.equal(ui.previous.hidden, true);
assert.equal(ui.previous.children.length, 0);
assert.equal(ui.status.children[1].textContent, "download next.zip ↓");
assert.equal(ui.status.children[2].textContent, "zip");
assert.equal(ui.failure.hidden, true);
assert.equal(workers.length, 4);
assert.ok(workers.every(url => url === base + "worker.js?v=" + engine));
console.log("PASS  Retry preserves the previous download until a successful replacement");

const assets = [];
const self = {location: new URL(workers[0]), postMessage() {}};
runInNewContext(read("worker.js"), {
  self, importScripts: url => assets.push(url),
  fetch: async url => { assets.push(url); return {ok: false}; },
});
await self.onmessage({data: {buffer: new ArrayBuffer(0), lang: "en"}});
assert.deepEqual(assets, ["./wasm_exec.js?v=" + engine, "./converter.wasm?v=" + engine]);
console.log("PASS  Worker, Go runtime and WebAssembly share the engine version");
