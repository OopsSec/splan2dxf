// Keep File handles for this tab only. The converter reads one explicit choice.
// No thumbnails, speculative conversions, stored paths or directory uploads.
"use strict";
window.splanFolder = convert => {
  const byId = id => document.getElementById(id);
  const root = byId("folder");
  const nav = byId("folder-nav");
  const choose = byId("choose");
  const dialog = byId("drawing");
  const input = document.createElement("input");
  input.type = "file";
  if (!root || !nav || !("webkitdirectory" in input)) return;

  const lang = document.documentElement.lang;
  const words = {
    en: {
      open:"Open folder", close:"Close list", filter:"Filter by file or subfolder",
      hint:"Includes subfolders. Only the drawing you choose is read.",
      empty:"No .spl7 or .spl8 drawings in this folder.", none:"No matches",
      file:"File", prev:"Previous file", next:"Next file", back:"Previous results", more:"Next results"
    },
    ru: {
      open:"Открыть папку", close:"Закрыть список", filter:"Поиск по имени или подпапке",
      hint:"Включая подпапки. Читается только выбранный чертёж.",
      empty:"В папке нет чертежей .spl7 или .spl8.", none:"Нет совпадений",
      file:"Файл", prev:"Предыдущий файл", next:"Следующий файл", back:"Назад по списку", more:"Дальше по списку"
    },
    de: {
      open:"Ordner öffnen", close:"Liste schließen", filter:"Datei oder Ordner suchen",
      hint:"Mit Unterordnern. Nur die gewählte Zeichnung wird gelesen.",
      empty:"Keine .spl7- oder .spl8-Dateien im Ordner.", none:"Keine Treffer",
      file:"Datei", prev:"Vorherige Datei", next:"Nächste Datei", back:"Vorherige Ergebnisse", more:"Weitere Ergebnisse"
    }
  };
  const t = words[lang] || words.en;
  function element(tag, id, text) {
    const el = document.createElement(tag);
    if (id) el.id = "folder-" + id;
    if (text) el.textContent = text;
    return el;
  }
  function button(id, text, hint) {
    const el = element("button", id, text);
    el.type = "button";
    if (hint) {
      el.title = hint;
      el.setAttribute("aria-label", hint);
    }
    return el;
  }

  input.id = "folder-input";
  input.webkitdirectory = true;
  input.multiple = input.hidden = true;
  const controls = element("fieldset", "controls");
  controls.setAttribute("aria-label", t.open);
  const open = button("open", t.open);
  open.title = t.hint;
  const close = button("close", t.close);
  const filter = element("input", "filter");
  filter.type = "search";
  filter.autocomplete = "off";
  filter.spellcheck = false;
  filter.placeholder = t.filter;
  filter.setAttribute("aria-label", t.filter);
  const panel = element("div", "panel");
  const heading = element("div", "heading");
  const title = element("bdi", "title");
  const count = element("span", "count");
  count.setAttribute("role", "status");
  const list = element("div", "files");
  const back = button("back", "←", t.back);
  const more = button("more", "→", t.more);
  const prev = button("prev", "←", t.prev);
  const next = button("next", "→", t.next);
  const position = element("span", "position");
  panel.hidden = close.hidden = true;
  nav.append(prev, position, next);
  heading.append(title, back, count, more);
  panel.append(heading, filter, list);
  controls.append(input, open, close, panel);
  root.append(controls);

  const collator = new Intl.Collator(lang, {numeric:true, sensitivity:"base"});
  const clean = s => s.replace(/[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/g, "�");
  const normalize = s => s.normalize("NFC").toLocaleLowerCase(lang);
  const limit = 25;
  let files = [], matches = [], offset = 0, selected = -1, busy = false, opened = null;
  let converted = false;
  function sync() {
    controls.disabled = busy || choose.disabled;
    prev.disabled = controls.disabled || selected <= 0;
    next.disabled = controls.disabled || selected + 1 >= matches.length;
  }
  new MutationObserver(sync).observe(choose, {attributes:true, attributeFilter:["disabled"]});
  sync();

  async function show(index) {
    if (busy || choose.disabled || !matches[index]) return;
    const source = matches[index].file;
    const direction = dialog.open ? (index > selected ? next : prev) : null;
    if (dialog.open) dialog.close();
    busy = true;
    converted = false;
    sync();
    try {
      await convert(source);
      // The viewer opens automatically. On the converter page the preview
      // normally waits for a click, but folder navigation requests it directly.
      const view = byId("view");
      if (converted && opened === source && !dialog.open && !view.hidden) {
        view.click();
      }
    } finally {
      busy = false;
      sync();
      if (direction && dialog.open && !direction.disabled) direction.focus();
    }
  }

  // Limit the number of DOM nodes even for large libraries. Navigation
  // follows the same filtered, naturally sorted paths across result pages.
  function render() {
    const end = Math.min(offset + limit, matches.length);
    const paged = matches.length > limit;
    back.hidden = more.hidden = !paged;
    back.disabled = offset === 0;
    more.disabled = end === matches.length;
    count.textContent = !files.length ? t.empty : !matches.length ? t.none :
      (paged ? (offset + 1) + "–" + end + " / " : "") + matches.length;
    list.replaceChildren();
    for (let i = offset; i < end; i++) {
      const row = button();
      const {path} = matches[i];
      const slash = path.lastIndexOf("/");
      row.append(element("bdi", "", path.slice(slash + 1)));
      if (slash >= 0) row.append(element("small", "", path.slice(0, slash)));
      row.title = path;
      if (i === selected) row.setAttribute("aria-current", "true");
      row.onclick = () => show(i);
      list.append(row);
    }
    list.scrollTop = 0;
    nav.hidden = selected < 0 || matches.length < 2;
    position.textContent = nav.hidden ? "" : t.file + " " + (selected + 1) + " / " + matches.length;
    prev.title = matches[selected - 1]?.path || t.prev;
    next.title = matches[selected + 1]?.path || t.next;
    sync();
  }
  function search() {
    const query = normalize(filter.value.trim());
    matches = query ? files.filter(entry => entry.key.includes(query)) : files;
    selected = matches.findIndex(entry => entry.file === opened);
    offset = 0;
    render();
  }
  window.splanFolderOpened = source => {
    if (!files.length) return;
    converted = true;
    opened = files.some(entry => entry.file === source) ? source : null;
    selected = matches.findIndex(entry => entry.file === opened);
    if (selected >= 0) offset = Math.floor(selected / limit) * limit;
    render();
    const current = list.querySelector("[aria-current]");
    if (current) list.scrollTop = current.offsetTop - list.clientHeight / 2;
  };
  open.onclick = () => { if (!choose.disabled && !busy) input.click(); };
  input.onchange = () => {
    if (busy || choose.disabled) { input.value = ""; return; }
    files = [];
    const first = input.files[0]?.webkitRelativePath || "";
    title.textContent = clean(first.split("/")[0]);
    for (const file of input.files) {
      if (!/\.spl[78]$/i.test(file.name)) continue;
      const path = clean((file.webkitRelativePath || file.name).replace(/^[^/]+\//, ""));
      files.push({file, path, key:normalize(path)});
    }
    input.value = filter.value = "";
    opened = null;
    files.sort((a,b) => collator.compare(a.path,b.path));
    panel.hidden = close.hidden = false;
    filter.hidden = !files.length;
    search();
    panel.scrollIntoView({block:"nearest"});
  };
  close.onclick = () => {
    files = [];
    opened = null;
    title.textContent = filter.value = "";
    close.hidden = panel.hidden = true;
    search();
    open.focus();
  };
  filter.oninput = search;
  dialog.addEventListener("close", () => {
    if (!dialog.open && !busy && !choose.disabled) list.querySelector("[aria-current]")?.focus();
  });
  filter.onkeydown = event => {
    if (event.key === "Enter" && !event.isComposing && matches.length === 1) show(0);
  };
  back.onclick = () => { offset -= limit; render(); };
  more.onclick = () => { offset += limit; render(); };
  prev.onclick = () => show(selected - 1);
  next.onclick = () => show(selected + 1);
};
