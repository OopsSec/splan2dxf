// Offline UI checks with browser APIs stubbed. smoke.mjs exercises the real WASM.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const read = name => readFileSync(new URL(name, import.meta.url), "utf8");
const base = "https://example.test/splan2dxf/";
const engine = "abcdef012345";
const events = {};
class Element {
  constructor(tag) { this.tag = tag; }
  children = [];
  dataset = {};
  classList = {toggle() {}, remove() {}};
  focus() { document.activeElement = this; }
  scrollIntoView() {}
  setAttribute(name, value) { this[name] = value; }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = items; }
  set textContent(s) { this.text = s; this.children = []; }
  get textContent() { return this.text; }
}
const ids = "convert file choose demo status feedback failure previous share share-status librecad profile-note";
const ui = Object.fromEntries(ids.split(" ").map(id => [id, new Element()]));
const keys = "invalid size empty legacy signature htmlPage lfsPointer reading loading busy cancel cancelled failed timeout download previous done zip sheets objects texts profileChanged";
ui.convert.dataset.engine = engine;
ui.convert.dataset.messages = JSON.stringify(Object.fromEntries(keys.split(" ").map(k => [k, k])));
ui.previous.hidden = true;
ui.librecad.checked = false;
const document = {
  currentScript: {src: base + "app.js?v=other"}, documentElement: {lang: "ru"},
  getElementById: id => ui[id], createElement: tag => new Element(tag),
  addEventListener: (name, fn) => { events[name] = fn; },
};
const urls = [], revoked = [], workers = [];
class TestURL extends URL {
  static createObjectURL(blob) { return "blob:test-" + urls.push(blob); }
  static revokeObjectURL(url) { revoked.push(url); }
}
let result, activeWorker, timer, fetchDemo;
class Worker {
  constructor(url) { workers.push(url.href); activeWorker = this; }
  postMessage({buffer, lang}) {
    assert.equal(lang, "ru");
    assert.ok(buffer.byteLength > 0);
    if (result) this.onmessage({data: result});
  }
  terminate() { this.terminated = true; }
}
const window = {};
runInNewContext(read("app.js"), {
  window, document, Worker, URL: TestURL, Blob, AbortController,
  fetch: (...args) => fetchDemo(...args),
  setTimeout: fn => { timer = fn; }, clearTimeout: () => { timer = null; },
});
const file = (name, data = "\x07SPLAN80") => new File([data], name);
function drop(...files) {
  const done = events.drop({dataTransfer: {types: ["Files"], files}, preventDefault() {}});
  files.length = 0; // Browsers clear access when the drop event returns.
  return done;
}
let readLarge = false;
const pointer = "version https://git-lfs.github.com/spec/v1\noid sha256:" + "a1".repeat(32) + "\nsize 50401\n";
for (const [label, ...inputs] of [
  ["invalid"], ["invalid", file("a.spl8"), file("b.spl8")], ["invalid", file("a.txt")],
  ["legacy", file("A.SPL")], ["signature", file("b.sPl7", "not sPlan")], ["legacy", file("old.spl8", "\x07SPLAN60")],
  ["empty", file("blank.spl8", "")], ["signature", file("short.spl8", "s")],
  ["signature", file("renamed.spl8", "Not sPlan")],
  ["htmlPage", file("saved.spl7", "\n\n\n\n\n\n<!DOCTYPE html>\n<html lang=\"en\">")],
  ["htmlPage", file("saved.spl8", "\uFEFF \t\r\n<HtMl lang=\"de\">")],
  ["htmlPage", file("short.spl8", "<html>")],
  ["lfsPointer", file("pointer.spl8", pointer)],
  ["lfsPointer", file("pointer.spl7", pointer.replaceAll("\n", "\r\n"))],
  ["signature", file("other.spl8", "<htmlx>")],
  ["signature", file("other.spl8", "<!DOCTYPE html5>")],
  ["signature", file("other.spl8", "\x00<html>")],
  ["signature", file("other.spl8", " ".repeat(256) + "<html>")],
  ["signature", file("other.spl7", pointer.replace("v1", "v10"))],
  ["signature", file("other.spl7", "version https://git-lfs.github.com/spec/v1\n")],
  ["size", {name: "large.spl8", size: (16 << 20) + 1, arrayBuffer() { readLarge = true; }}],
]) {
  await drop(...inputs);
  assert.equal(ui.status.textContent, label);
  assert.equal(ui.failure.hidden, false);
  assert.equal(ui.choose.disabled, false);
  assert.equal(document.activeElement, ui.status);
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
assert.equal(document.activeElement, link);
assert.equal(urls[0].type, "image/vnd.dxf");
await drop(file("bad.spl8", ""));
for (const error of [{error: "Sheet 2"}, {failed: true}, output("unknown"),
  {...output("dxf"), data: new Uint8Array()}]) {
  assert.equal(ui.previous.hidden, false);
  assert.equal(ui.previous.children[0], link);
  assert.equal(link.textContent, "previous Плата <A&B>.dxf ↓");
  result = error;
  await drop(file("next.spl8"));
  assert.equal(ui.status.textContent, error.error || "failed");
  assert.deepEqual(revoked, []);
}
let preview;
window.splanPreview = async (data, name) => { preview = {data, name}; throw new Error("Preview unavailable"); };
result = {...output("zip"), warnings: ["Sheet 2: <note>"]};
const maxSize = new Uint8Array(16 << 20);
maxSize.set(new TextEncoder().encode("\x07SPLAN80"));
await drop(file("next.spl8", maxSize));
assert.deepEqual(revoked, [link.href]);
assert.equal(ui.previous.hidden, true);
assert.equal(ui.previous.children.length, 0);
assert.equal(ui.status.children[1].textContent, "download next.zip ↓");
const [zip, details] = ui.status.children.slice(1);
assert.deepEqual(details.children.map(n => n.textContent), ["zip", "Sheet 2: <note>"]);
assert.equal(urls[1].type, "application/zip");
assert.equal(preview.data, result);
assert.equal(preview.name, "next.zip");
assert.equal(ui.failure.hidden, true);
assert.equal(workers.length, 6);
assert.ok(workers.every(url => url === base + "worker.js?v=" + engine));
console.log("PASS  Retry preserves the previous download until a successful replacement");

const cancel = () => ui.status.children.find(n => n.tag === "button").onclick();
const pending = () => new Promise(() => {});
const slow = {name: "slow.spl8", size: 8, arrayBuffer: pending};
const reading = drop(slow);
assert.equal(ui.status.children[0].textContent, "reading");
assert.equal(ui.choose.disabled, true);
assert.equal(ui.demo.disabled, true);
await drop(file("ignored.spl8"));
cancel();
await reading;
assert.equal(ui.status.textContent, "cancelled");
assert.equal(ui.failure.hidden, true);
assert.equal(document.activeElement, ui.choose);
assert.equal(workers.length, 6);
assert.equal(timer, null);
const stalled = drop(slow);
timer();
await stalled;
assert.equal(ui.status.textContent, "timeout");
assert.equal(ui.choose.disabled, false);
assert.equal(ui.demo.disabled, false);
assert.equal(ui.failure.hidden, false);
console.log("PASS  Slow reads can be cancelled or time out before a worker starts");

result = null;
for (const [trigger, expected] of [
  ["cancel", "cancelled"], ["timeout", "timeout"], ["onerror", "failed"], ["onmessageerror", "failed"],
]) {
  const attempt = drop(file("test.spl8"));
  await new Promise(resolve => setImmediate(resolve));
  const worker = activeWorker;
  assert.equal(ui.status.children[0].textContent, "loading");
  worker.onmessage({data: {phase: "converting"}});
  assert.equal(ui.status.children[0].textContent, "busy");
  if (trigger === "cancel") cancel();
  else if (trigger === "timeout") timer();
  else worker[trigger](new Error("Worker failed"));
  await attempt;
  worker.onmessage({data: output("dxf")}); // A stale event cannot replace the ZIP.
  assert.equal(ui.status.textContent, expected);
  assert.equal(worker.terminated, true);
  assert.equal(timer, null);
  assert.equal(ui.previous.hidden, false);
  assert.deepEqual(ui.previous.children, [zip, details]);
  assert.equal(zip.textContent, "previous next.zip ↓");
  assert.deepEqual(revoked, [link.href]);
}
console.log("PASS  Progress, cleanup and ZIP instructions survive worker failures and cancellation");

let signal;
fetchDemo = (_, options) => { signal = options.signal; return pending(); };
const sample = ui.demo.onclick();
cancel();
await sample;
assert.equal(signal.aborted, true);
fetchDemo = async () => ({ok: false});
await ui.demo.onclick();
assert.equal(ui.status.textContent, "failed");
assert.deepEqual(revoked, [link.href]);
fetchDemo = async url => {
  assert.equal(url.href, base + "demo.spl8");
  return {ok: true, arrayBuffer: () => file("demo.spl8").arrayBuffer()};
};
result = output("dxf");
await ui.demo.onclick();
assert.equal(ui.status.children[1].download, "demo.dxf");
assert.deepEqual(revoked, [link.href, zip.href]);
assert.equal(ui.failure.hidden, true);
console.log("PASS  Demo cancellation and fetch error allow retry, preview errors do not hide a download");

// Changing a preference must not change an existing file or mislabel it.
const original = ui.status.children[1].href;
const note = ui["profile-note"];
function profile(enabled) {
  ui.librecad.checked = enabled;
  ui.librecad.onchange();
}
profile(true);
assert.equal(note.textContent, "profileChanged");
assert.equal(ui.status.children[1].href, original);
profile(false);
assert.equal(note.textContent, "");
profile(true);
await drop(file("broken.spl8",""));
assert.equal(ui.previous.children[0].href, original);
assert.equal(note.textContent, "profileChanged");
result = output("dxf");
await ui.demo.onclick();
assert.notEqual(ui.status.children[1].href, original);
assert.equal(note.textContent, "");
profile(false);
assert.equal(note.textContent, "profileChanged");
console.log("PASS  LibreCAD profile change, failed replacement and successful retry");

const assets = [];
const self = {location: new URL(workers[0]), postMessage() {}};
runInNewContext(read("worker.js"), {
  self, importScripts: url => assets.push(url),
  fetch: async url => { assets.push(url); return {ok: false}; },
});
await self.onmessage({data: {buffer: new ArrayBuffer(0), lang: "en"}});
assert.deepEqual(assets, ["./wasm_exec.js?v=" + engine, "./converter.wasm?v=" + engine]);
console.log("PASS  Worker, Go runtime and WebAssembly share the engine version");
