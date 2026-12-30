// Run after site/build.py. The browser suite exercises real SVG documents.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";

const source = new URL("../build/pages/frame-geometry.js", import.meta.url);
const window = {};
runInNewContext(readFileSync(source, "utf8"), {window});
const {format, check} = window.splanFrameGeometry;

for (const [name, w, h] of [
  ["A0", 841, 1189], ["A1", 594, 841], ["A2", 420, 594],
  ["A3", 297, 420], ["A4", 210, 297]
]) {
  assert.equal(format(w, h), name);
  assert.equal(format(h, w), name);
  assert.equal(format(w + 0.01, h - 0.01), name);
  assert.equal(format(w, h + 0.011), null);
}
assert.equal(format(215.9, 279.4), null);

// Model only the attributes used by the checker, in preview.go's vocabulary.
const root = {hasAttribute: () => false};
function path(d, extra = {}, parentNode = root) {
  const attrs = {d, stroke:"#000000", "stroke-width":"0.7", ...extra};
  return {parentNode, getAttribute: key => attrs[key] ?? null, hasAttribute: key => attrs[key] != null};
}
function inspect(paths, width = 210, height = 297, shortForm = false) {
  const doc = {documentElement:root, getElementsByTagName(tag) {
    assert.equal(tag, "path");
    return paths;
  }};
  return check(doc, width, height, shortForm);
}
function gaps(...args) {
  return Object.fromEntries(inspect(...args).map(edge => [edge.key, edge.missing]));
}

const outlineOnly = {left:0, top:0, right:0, bottom:0, titleTop:0};
const complete = {...outlineOnly, codeLeft:0, codeRight:0, codeBottom:0};
const noCode = {codeLeft:15, codeRight:15, codeBottom:110};
const outline = "M20 5 205 5 205 292 20 292";
const title = path("M20 237 L205 237");
const box = path("M85 237 85 252 195 252 195 237");
assert.equal(inspect([], 297, 210).length, 0);
assert.equal(inspect([], 215.9, 279.4).length, 0);
assert.deepEqual(gaps([path(outline + " 20 5"), title, box]), complete);
assert.deepEqual(gaps([path(outline + "Z"), title, box]), complete);
assert.deepEqual(gaps([path(outline), title, box]), {...complete, left:287});

// Clip overshoots, union overlaps and duplicates, and keep distinct gaps.
const split = [
  path("M210 5 L130 5"), path("M20 5 L90 5"), path("M90 5 L8 5"),
  path("M75 5 L95 5"), path("M100 5 L110 5"),
  path("M20.01 292 L20.01 150.01"), path("M20 5 L20 150"),
  path("M205.02 5 L205.02 292"), path("M20 292 L205 291")
];
assert.deepEqual(gaps(split), {left:0, top:25, right:287, bottom:185, titleTop:185, ...noCode});
const [left, top, right] = inspect(split);
assert.deepEqual(Array.from(top.gaps, span => [...span]), [[95, 100], [110, 130]]);
assert.deepEqual(Array.from(right.gaps, span => [...span]), [[5, 292]]);
assert.equal(left.gaps.length, 0);

// A nearby curve, mask or dashed line must not complete the title boundary.
const line = "M20 237 L205 237";
for (const candidate of [
  path("M20 237 C30 236 150 237 205 237"), path("M20 237 205 237Z M20 237 205 237"),
  path("M20 237 205 237 205 292 20 292Z", {fill:"white", stroke:null}),
  path(line, {stroke:"#ffffff"}), path(line, {"stroke-dasharray":"1.5 .75"}),
  path(line, {transform:"translate(0 10)"}), path(line, {}, {})
]) {
  assert.equal(gaps([candidate]).titleTop, 185, candidate.getAttribute("d"));
}

// On A3 the title block shares its bottom and right edges with the frame.
const a3 = [path("M20 5 415 5 415 292 20 292Z"), path("M415 277 230 277 230 292"),
            path("M295 277 L295 292"), path("M395 277 L395 292")];
assert.deepEqual(gaps(a3, 420, 297, true), {...outlineOnly, titleLeft:0, codeLeft:0, codeRight:0});
assert.deepEqual(gaps(a3, 420, 297, false), {...outlineOnly, titleTop:185, titleLeft:40, ...noCode});
assert.deepEqual(gaps([
  path("M20 5 292 5 292 415 20 415Z"), path("M107 415 107 360 292 360"),
  path("M172 360 172 375 282 375 282 360")
], 297, 420), {...complete, titleLeft:0});
console.log("PASS  A0–A4 sizes, split frame edges, excluded paths and both title block heights");
