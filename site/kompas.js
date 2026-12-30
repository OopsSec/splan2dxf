// The A4 sample has two terminal circles with radius 1.5 mm, 102 mm apart.
// A shortest-distance measurement can hit a rim instead of a centre.
(() => {
  "use strict";
  const field = document.getElementById("terminal-reading");
  const hint = document.getElementById("terminal-hint");
  const initial = hint.textContent;
  function diagnose() {
    const raw = field.value.trim().replace(",", ".");
    const value = Number(raw);
    const near = n => Math.abs(value - n) < 0.005;
    let key = "other";
    if (!raw) key = "empty";
    else if (!/^(?:\d+(?:\.\d*)?|\.\d+)$/.test(raw) || !(value > 0)) key = "invalid";
    else if (near(102)) key = "centres";
    else if (near(99) || near(100.5)) key = "rims";
    else if (near(102 * 25.4) || near(102 / 25.4)) key = "inch";
    field.setAttribute("aria-invalid", String(key === "invalid"));
    hint.dataset.kind = key;
    hint.textContent = key === "empty" ? initial : hint.dataset[key];
  }
  field.addEventListener("input", diagnose);
  diagnose();
  document.getElementById("terminal-form").hidden = false;
})();
