// Run before the stylesheet on Pages. Offline builds run after cloning their UI.
(() => {
  "use strict";
  const key = "splan2dxf.theme";
  const root = document.documentElement;
  const themes = ["blue", "graphite", "classic", "mint"];
  function read() {
    try { return localStorage.getItem(key); }
    catch { return null; } // file: URLs and privacy settings can block storage.
  }
  const valid = value => themes.includes(value) ? value : "blue";
  root.dataset.theme = valid(read());

  function init() {
    const panel = document.getElementById("settings");
    const open = document.getElementById("settings-open");
    if (!panel || !open || !panel.showModal) return;
    const options = panel.querySelectorAll('input[name="theme"]');
    const notice = document.getElementById("theme-temporary");
    const bar = document.querySelector('meta[name="theme-color"]');
    const pictures = [...document.querySelectorAll("[data-graphite][data-classic]")].map(el => {
      const attr = el.hasAttribute("src") ? "src" : "href";
      return {el, attr, blue: el.getAttribute(attr)};
    });

    function apply(value) {
      const theme = valid(value);
      root.dataset.theme = theme;
      for (const option of options) option.checked = option.value === theme;
      for (const {el, attr, blue} of pictures) {
        const source = theme === "blue" ? blue : theme === "graphite" ? el.dataset.graphite : el.dataset.classic;
        if (el.getAttribute(attr) !== source) el.setAttribute(attr, source);
      }
      if (bar) bar.content = getComputedStyle(root).getPropertyValue("--ink").trim();
    }

    apply(root.dataset.theme);
    open.hidden = false;
    open.onclick = () => {
      panel.showModal();
      panel.querySelector("input:checked").focus();
    };
    document.getElementById("settings-close").onclick = () => panel.close();
    for (const option of options) {
      option.onchange = () => {
        if (!option.checked) return;
        apply(option.value);
        try {
          localStorage.setItem(key, root.dataset.theme);
          notice.hidden = localStorage.getItem(key) === root.dataset.theme;
        } catch { notice.hidden = false; }
      };
    }
    // Also refresh a page that was kept alive in the back/forward cache.
    const sync = () => {
      if (notice.hidden) apply(read());
    };
    window.addEventListener("pageshow", event => { if (event.persisted) sync(); });
    window.addEventListener("storage", event => {
      if (event.key === key || event.key === null) sync();
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
