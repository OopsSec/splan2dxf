// Only expand the instructions. Opening a public link must never start printing.
(() => {
  const panel = document.getElementById("worksheet");
  const button = document.getElementById("lab-print");
  function openWorksheet() {
    if (location.hash === "#worksheet") panel.open = true;
  }
  openWorksheet();
  window.addEventListener("hashchange", openWorksheet);
  if (typeof window.print === "function") {
    button.hidden = false;
    button.addEventListener("click", () => window.print());
  }
})();
