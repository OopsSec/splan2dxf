"use strict";
// Compare a known length to the number reported by DIST. Never modify the DXF.
(() => {
  const panel = document.getElementById("cad-measure");
  const known = document.getElementById("known");
  const measured = document.getElementById("measured");
  const result = document.getElementById("dist-result");
  const initial = result.textContent;
  const format = new Intl.NumberFormat(document.documentElement.lang, {maximumSignificantDigits: 10});

  function parse(input) {
    const value = input.value.trim().replace(",", ".");
    if (!/^(?:\d+(?:\.\d*)?|\.\d+)$/.test(value)) return NaN;
    return Number(value);
  }

  function update() {
    const ref = parse(known), distance = parse(measured);
    const empty = !known.value.trim() || !measured.value.trim();
    let kind = "empty", message = initial;
    if (!empty && !(ref > 0 && distance > 0)) {
      kind = "invalid";
      message = result.dataset.invalid;
    } else if (!empty) {
      const ratio = distance / ref;
      const factor = Math.max(ratio, 1 / ratio);
      // DIST can show 34 mm as 1.34 inches. Only allow half a last digit
      // for a two-place reading, where a tiny length cannot round to a false match.
      const inches = ref / 25.4;
      const roundedInches = inches >= 1 && /[.,]\d{2}$/.test(measured.value.trim()) &&
        Math.abs(distance - inches) <= .005;
      if (ratio === 1) kind = "same";
      else if (Math.abs(factor / 25.4 - 1) < .001 || roundedInches) kind = "inch";
      else if (Math.abs(factor / 1000 - 1) < .001) kind = "metric";
      else kind = "other";
      message = result.dataset.ratio + " = " + format.format(ratio) + ". " + result.dataset[kind];
    }
    result.dataset.kind = kind;
    result.textContent = message;
  }

  panel.addEventListener("input", update);
  update();
  panel.hidden = false;
})();
