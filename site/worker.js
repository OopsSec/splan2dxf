// Only static engine assets are fetched. No name or drawing bytes go on the wire.
"use strict";
importScripts("./wasm_exec.js" + self.location.search);

self.onmessage = async ({data: {buffer, lang, libreCAD}}) => {
  try {
    const response = await fetch("./converter.wasm" + self.location.search);
    if (!response.ok) throw new Error();
    const go = new Go();
    const {instance} = await WebAssembly.instantiate(await response.arrayBuffer(), go.importObject);
    go.run(instance).catch(() => self.postMessage({failed: true}));
    self.postMessage({phase: "converting"});
    const result = self.splanConvert(new Uint8Array(buffer), lang, libreCAD);
    self.postMessage(result, result.data ? [result.data.buffer] : []);
  } catch {
    self.postMessage({failed: true});
  }
};
