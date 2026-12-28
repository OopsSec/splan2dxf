// Only the bundled templates and the two public examples can be selected.
"use strict";
(() => {
  const supported = ["en", "ru", "de"];
  const requested = location.hash.slice(1);
  const preferred = navigator.language.split("-")[0].toLowerCase();
  const language = [requested, preferred, "en"].find(lang => supported.includes(lang));
  document.documentElement.lang = language;
  const view = document.getElementById("ui-" + language);
  document.getElementById("app").append(view.content.cloneNode(true));
  const select = document.getElementById("language");
  select.value = language;
  select.onchange = () => {
    if ((document.querySelector("#status a, #previous a") || document.getElementById("choose").disabled)
        && !confirm(select.dataset.reset)) {
      select.value = language;
      return;
    }
    history.replaceState(null, "", "#" + select.value);
    location.reload();
  };
  const worker = new Blob([document.getElementById("embedded-worker").textContent], {type:"text/javascript"});
  window.splanOffline = {
    worker: URL.createObjectURL(worker),
    read(id) {
      const data = atob(document.getElementById("data-" + id).textContent);
      const bytes = new Uint8Array(data.length);
      for (let i = 0; i < data.length; ++i) bytes[i] = data.charCodeAt(i);
      return bytes.buffer;
    }
  };
})();
