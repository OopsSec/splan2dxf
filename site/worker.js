// Only static engine assets are fetched. No name or drawing bytes go on the wire.
"use strict";
// The portable build prepends the same Go runtime to this worker.
if (typeof Go === "undefined") importScripts("./wasm_exec.js" + self.location.search);

self.onmessage = async ({data: {buffer, lang, libreCAD, encoding, wasm, indices, partsLang, format}}) => {
  try {
    if (!wasm) {
      const response = await fetch("./converter.wasm" + self.location.search);
      if (!response.ok) throw new Error();
      wasm = await response.arrayBuffer();
    }
    const go = new Go();
    const {instance} = await WebAssembly.instantiate(wasm, go.importObject);
    go.run(instance).catch(() => self.postMessage({failed: true}));
    self.postMessage({phase: "converting"});
    const result = self.splanConvert(new Uint8Array(buffer), lang, libreCAD, encoding, indices, partsLang, format);
    const transfer = result.data ? [result.data.buffer] : [];
    // Keep the exact snapshot behind the drawing or list if the file on
    // disk changes. Transfer its ownership instead of copying it.
    if (result.previews?.length || result.sheetInfo?.length) {
      result.sourceBytes = buffer;
      transfer.push(buffer);
    }
    self.postMessage(result, transfer);
  } catch {
    self.postMessage({failed: true});
  }
};
