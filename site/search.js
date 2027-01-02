// Shared by the drawing and parts list. Each view owns its own two switches.
"use strict";
window.splanSearch = (prefix, refresh) => {
  const caseButton = document.getElementById(prefix + "-case");
  const exactButton = document.getElementById(prefix + "-exact");
  let sensitive = false, exact = false;
  function set(useCase, whole) {
    sensitive = useCase;
    exact = whole;
    caseButton.setAttribute("aria-pressed", String(sensitive));
    exactButton.setAttribute("aria-pressed", String(exact));
  }
  caseButton.onclick = () => {
    set(!sensitive, exact);
    refresh(true);
  };
  exactButton.onclick = () => {
    set(sensitive, !exact);
    refresh(false);
  };
  // Fold only non-breaking spaces. Never rewrite source labels or grouping keys.
  function key(text) {
    const normalized = text.normalize("NFC").replace(/[\u00a0\u202f]/g, " ");
    return sensitive ? normalized : normalized.toLowerCase();
  }
  return {
    key,
    matches: (label, query) => exact ? label.trim() === query : label.includes(query),
    get exact() { return exact; },
    get active() { return sensitive || exact; },
    reset: () => set(false, false)
  };
};
