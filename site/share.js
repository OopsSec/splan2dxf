"use strict";
// Only pre-built public URLs can be copied. Never serialize a project, search
// term, file name, user-supplied query or arbitrary fragment into a link.
(() => {
  const byId = id => document.getElementById(id);
  const panel = byId("public-links");
  if (!panel?.showModal) return;
  const open = byId("share-open");
  const target = byId("share-target");
  const field = byId("share-url");
  const note = byId("share-status");
  const copy = byId("share");
  const send = byId("share-native");
  const example = byId("share-example");
  const page = document.querySelector('link[rel="canonical"]').href;
  const destinations = Array.from(target.options, option => option.value);
  const langs = Array.from(document.querySelectorAll(".languages a"), link => [link, link.href]);
  const kompas = !!document.querySelector(".kompas-hero");
  let selected = 0;
  let selectedExample = 0;

  function selectPublicLink(hash, source) {
    const index = Math.max(0, destinations.indexOf(page + hash));
    const safeHash = new URL(destinations[index]).hash;
    // In the KOMPAS guide the article section and the open drawing can
    // be shared independently. Loading a local file still resets both.
    if (!kompas || source !== "section") {
      selectedExample = index;
      if (example) example.hidden = !["#compare", "#sheets", "#a4", "#demo", "#frame", "#spl7"].includes(safeHash);
    }
    if (!kompas || source !== "example") {
      selected = index;
      for (const [link, url] of langs) link.href = url + safeHash;
    }
  }
  function refresh() {
    field.value = destinations[target.selectedIndex];
    note.textContent = "";
  }
  function show(index) {
    target.selectedIndex = index;
    refresh();
    panel.showModal();
    target.focus();
  }
  function manual() {
    field.focus();
    field.select();
    note.textContent = copy.dataset.manual;
  }
  selectPublicLink(location.hash);
  const parts = !!document.querySelector(".parts-hero");
  const review = !!document.querySelector(".review-hero");
  window.addEventListener("hashchange", () => {
    selectPublicLink(location.hash, "section");
    if (byId("drawing")?.open || panel.open) return;
    const button = {"#compare":"compare-demo", "#demo":"sample-sheet", "#sheets":"variants", "#a4":"indicator", "#frame":"frame-demo", "#spl7":"relay"}[location.hash];
    if (selected && button) byId(button)?.click();
  });
  const buttons = byId("dxf-samples")
    ? {"try-dxf":"#demo", "try-indicator":"#indicator"}
    : {"compare-demo":"#compare", variants:"#sheets", relay:"#spl7", indicator:"#a4", "frame-demo":"#frame", "sample-sheet":"#demo",
       demo:review ? "#compare" : parts ? "#sheets" : "#demo"};
  for (const [id, hash] of Object.entries(buttons)) {
    byId(id)?.addEventListener("click", () => selectPublicLink(hash, "example"));
  }
  document.addEventListener("change", event => {
    if (event.target.type === "file") selectPublicLink("");
  }, true);
  document.addEventListener("drop", event => {
    if (event.dataTransfer?.types.includes("Files")) selectPublicLink("");
  }, true);
  document.addEventListener("click", event => {
    if (event.target.closest("#folder-files, #folder-prev, #folder-next")) selectPublicLink("");
  }, true);

  target.onchange = refresh;
  field.onclick = () => field.select();
  open.onclick = () => show(selected);
  const trial = byId("share-trial");
  const trialIndex = destinations.indexOf(page + "#challenge");
  if (trial && trialIndex >= 0) {
    trial.hidden = false;
    trial.onclick = () => show(trialIndex);
  }
  if (example) example.onclick = () => show(selectedExample);
  byId("share-close").onclick = () => panel.close();
  if (navigator.share) {
    send.hidden = false;
    send.onclick = async () => {
      const url = destinations[target.selectedIndex];
      try {
        await navigator.share({title:"splan2dxf", url});
        panel.close();
      } catch (error) {
        if (error.name !== "AbortError" && field.value === url) manual();
      }
    };
  }
  // The converter supplies a basic canonical-link handler. Replace it once
  // the deferred scripts have loaded and the destination picker is ready.
  document.addEventListener("DOMContentLoaded", () => {
    if (parts) byId("demo").onclick = () => byId("variants").click();
    if (review) byId("demo").onclick = () => byId("compare-demo").click();
    copy.onclick = async () => {
      const url = destinations[target.selectedIndex];
      try {
        await navigator.clipboard.writeText(url);
        if (field.value === url) note.textContent = copy.dataset.copied;
      } catch {
        if (field.value === url) manual();
      }
    };
    open.hidden = false;
  });
})();
