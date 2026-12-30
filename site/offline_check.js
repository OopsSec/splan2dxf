(() => {
  "use strict";
  const node = id => document.getElementById(id);
  const language = [location.hash.slice(1), navigator.language.split("-")[0].toLowerCase(), "en"]
    .find(code => ["en", "ru", "de"].includes(code));
  document.documentElement.lang = language;
  node("app").append(node("ui-" + language).content.cloneNode(true));
  document.title = node("inspect-title").textContent + " · splan2dxf";
  const select = node("language");
  select.value = language;
  select.onchange = () => {
    if (node("dxf-status").textContent && !confirm(select.dataset.reset)) {
      select.value = language;
      return;
    }
    history.replaceState(null, "", "#" + select.value);
    location.reload();
  };
  const worker = new Blob([node("dxf-worker").textContent], {type:"text/javascript"});
  function example(name) {
    const bytes = Uint8Array.from(atob(node("dxf-" + name).textContent), c => c.charCodeAt(0));
    return new File([bytes], name + ".dxf", {type:"image/vnd.dxf"});
  }
  window.splanDXFOffline = {
    worker: URL.createObjectURL(worker),
    demo: example("demo"),
    indicator: example("indicator"),
    onDrop(read) {
      const note = node("drop-note"), instruction = note.textContent;
      const reset = () => {
        note.textContent = instruction;
        note.removeAttribute("data-error");
      };
      node("dxf-actions").addEventListener("click", reset);
      document.addEventListener("dragover", event => {
        if (!event.dataTransfer.types.includes("Files")) return;
        event.preventDefault();
        node("inspect").classList.add("drag");
      });
      const leave = () => node("inspect").classList.remove("drag");
      document.addEventListener("dragleave", event => { if (!event.relatedTarget) leave(); });
      document.addEventListener("drop", event => {
        leave();
        if (!event.dataTransfer.types.includes("Files")) return;
        event.preventDefault();
        const files = event.dataTransfer.files;
        if (files.length < 1 || files.length > 2) {
          note.dataset.error = "true";
          note.textContent = note.dataset.count;
          return;
        }
        reset();
        read(files[0], files[1]);
      });
    }
  };
})();
