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
  const task = document.getElementById("lab-task");
  const copy = document.getElementById("lab-copy");
  const status = document.getElementById("lab-copy-status");
  // Only the static exercise and its canonical URL belong in a class message.
  const text = task.defaultValue;
  copy.hidden = false;
  copy.addEventListener("click", async () => {
    status.textContent = "";
    try {
      await navigator.clipboard.writeText(text);
      status.textContent = copy.dataset.copied;
    } catch {
      task.value = text;
      task.focus();
      task.select();
      status.textContent = copy.dataset.manual;
    }
  });
})();
