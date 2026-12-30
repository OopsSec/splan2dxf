// Read a second project locally. Keep the original DXF and print data apart
// from the review overlay. Only the primary preview survives leaving this mode.
"use strict";
(() => {
  const id = name => document.getElementById("diff-" + name);
  const dialog = document.getElementById("drawing");
  const {diff, overlay, bounds} = window.splanDiff;
  const words = {
    en: {
      back:"Back", title:"Compare sheets", choose:"Choose another file", drop:"Choose or drop a second .spl7 or .spl8 drawing here.",
      print:"Print comparison / PDF", pages:"Sheet pairs by number", page:"Sheet", absent:"No sheet", both:"Changes", old:"Removed", add:"Added",
      prev:"Previous object", next:"Next object", none:"No changes in the preview objects.", more:"More labels",
      order:"Drawing order changed. Check overlaps in A and B.", size:"Different paper sizes. Aligned at the top left.",
      raster:"Only image previews are compared.", skipped:"Some images are missing. Comparison is incomplete.",
      warnings:"File warnings. The comparison may be incomplete.",
      unavailable:"Sheet preview unavailable. This pair cannot be compared.", failed:"Cannot compare this pair.",
      note:"Counts refer to visible drawing objects. A move or edit can count as a removal and an addition. Hidden data and electrical connections are outside the comparison.",
      report:"Comparison of visible objects · not to scale", reset:"Use two sheets from A", outside:"This object extends beyond the sheet."
    },
    ru: {
      back:"Назад", title:"Сравнение листов", choose:"Выбрать другой файл", drop:"Выберите или перетащите сюда вторую схему .spl7 или .spl8.",
      print:"Отчёт / PDF", pages:"Листы по порядку", page:"Лист", absent:"Нет листа", both:"Изменения", old:"Убрано", add:"Добавлено",
      prev:"Предыдущий объект", next:"Следующий объект", none:"В объектах предпросмотра различий нет.", more:"Ещё надписей",
      order:"Порядок отрисовки изменился. Проверьте перекрытия в A и B.", size:"Размеры листов различаются. Совмещение по левому верхнему углу.",
      raster:"Сравниваются только миниатюры картинок.", skipped:"Часть изображений пропущена. Сравнение неполное.",
      warnings:"Предупреждения по файлам. Сравнение может быть неполным.",
      unavailable:"Нет предпросмотра листа. Сравнить эту пару нельзя.", failed:"Не удалось сравнить эту пару.",
      note:"Считаются видимые объекты. Правка или перенос могут дать одно удаление и одно добавление. Скрытые данные и электрические связи не проверяются.",
      report:"Сравнение видимых объектов · без сохранения масштаба", reset:"Два листа из A", outside:"Объект выходит за границы листа."
    },
    de: {
      back:"Zurück", title:"Blätter vergleichen", choose:"Andere Datei wählen", drop:"Wählen Sie eine zweite .spl7- oder .spl8-Datei oder ziehen Sie sie hierher.",
      print:"Vergleich drucken / PDF", pages:"Blattpaare nach Nummer", page:"Blatt", absent:"Kein Blatt", both:"Änderungen", old:"Entfernt", add:"Neu",
      prev:"Vorheriges Objekt", next:"Nächstes Objekt", none:"Keine Unterschiede in den Vorschauobjekten.", more:"Weitere Texte",
      order:"Zeichenreihenfolge geändert. Überlagerungen in A und B prüfen.", size:"Unterschiedliche Blattgrößen. Oben links ausgerichtet.",
      raster:"Nur die Bildvorschau wird verglichen.", skipped:"Bilder fehlen. Der Vergleich ist unvollständig.",
      warnings:"Dateiwarnungen. Der Vergleich kann unvollständig sein.",
      unavailable:"Blattvorschau fehlt. Dieses Paar kann nicht verglichen werden.", failed:"Vergleich fehlgeschlagen.",
      note:"Gezählt werden sichtbare Objekte. Ändern oder Verschieben kann als Entfernen und Hinzufügen zählen. Verdeckte Daten und elektrische Verbindungen werden nicht geprüft.",
      report:"Vergleich sichtbarer Objekte · nicht maßstäblich", reset:"Zwei Blätter aus A", outside:"Das Objekt liegt teilweise oder ganz außerhalb des Blatts."
    }
  };
  const t = words[document.documentElement.lang] || words.en;
  const a = id("a"), b = id("b"), file = id("file"), code = id("code");
  const button = id("print"), view = ["old", "both", "new"];
  const report = document.createElement("section");
  report.id = "diff-report";
  const clean = s => s.replace(/[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/g, "�");
  function node(tag, value, cls = "") {
    const el = document.createElement(tag);
    el.textContent = value;
    el.className = cls;
    return el;
  }
  const reset = node("button", t.reset);
  reset.id = "diff-reset";
  reset.type = "button";
  id("actions").append(reset);
  id("back").textContent = "← " + t.back;
  id("choose").textContent = t.choose;
  id("both").textContent = t.both;
  id("help").textContent = t.note;
  id("out").textContent = t.outside;
  for (const key of ["prev","next"]) {
    id(key).title = t[key];
    id(key).setAttribute("aria-label",t[key]);
  }
  const visible = (keys, show) => { for (const key of keys) id(key).hidden = !show; };
  const heading = document.getElementById("drawing-label");
  const originalTitle = heading.textContent;
  let primary, second, draw, restore, request, delta, parts, mark, reportURL, combined, mode;
  let warnings = [];

  function name(select, project, k) {
    const caption = id("name-" + k);
    caption.textContent = project ? clean(project.name) + (project.encoding ? " · " + project.encoding : "") : t.drop;
    caption.title = caption.textContent;
    select.replaceChildren();
    caption.classList.toggle("prompt", !project);
    select.hidden = !project;
    if (!project) return;
    project.pages.forEach((p,i) => {
      const name = p.name ? " · " + clean(p.name) : "";
      select.add(new Option((i+1) + name + " · " + p.width + "×" + p.height + " mm", i));
    });
    select.setAttribute("aria-label", k.toUpperCase() + " · " + t.page);
  }
  function clearReport() {
    button.disabled = true;
    const img = report.querySelector("img");
    if (img) img.onload = img.onerror = null;
    report.remove();
    report.replaceChildren();
    if (reportURL) URL.revokeObjectURL(reportURL);
    reportURL = null;
  }
  function prepareReport(svg) {
    if (!window.print) return;
    report.classList.toggle("landscape", delta.width > delta.height);
    const img = new Image();
    reportURL = URL.createObjectURL(new Blob([svg], {type:"image/svg+xml;charset=utf-8"}));
    const label = key => {
      const sel = id(key);
      return key.toUpperCase() + "  " + id("name-" + key).textContent + "  ·  " + sel.selectedOptions[0].text;
    };
    report.append(node("strong", t.title + "   /   splan2dxf"),
      node("div",label("a"),"old"),node("div",label("b"),"new"),id("counts").cloneNode(true),
      node("div",id("note").textContent,"diff-notes"), img, id("text").cloneNode(true), node("small", t.report + ". " + t.note));
    // Avoid duplicate IDs while the original controls remain in the document.
    for (const el of report.querySelectorAll("[id]")) el.removeAttribute("id");
    img.onload = () => { document.body.append(report); button.disabled = false; };
    img.src = reportURL;
  }
  function discard() {
    clearReport();
    visible(["tools", "note", "footer"], false);
    id("text").replaceChildren();
    id("note").textContent = "";
    id("out").hidden = true;
    delta = parts = combined = mode = null;
    mark = -1;
    draw(null);
  }
  function setNote(message = "", unchanged = false) {
    const lines = message ? [message] : [];
    if (warnings.length) lines.push(t.warnings, ...warnings);
    else if (!message && unchanged) lines.push(t.none);
    id("note").textContent = lines.join("\n");
    id("note").hidden = !lines.length;
  }
  function fail(message = t.failed) {
    discard();
    setNote(message);
  }

  function show(next, fit = false, focus) {
    if (!delta) return;
    const page = next === "old" ? primary.pages[+a.value] : second.pages[+b.value];
    if (next !== "both" && !page) return;
    if (!focus) mark = -1;
    id("out").hidden = !focus || (focus[0] - focus[2]/2 >= 0 && focus[1] - focus[3]/2 >= 0 &&
      focus[0] + focus[2]/2 <= page.width && focus[1] + focus[3]/2 <= page.height);
    id("at").textContent = mark === -1 ? "Δ " + parts.length : (mark+1) + " / " + parts.length;
    const sameView = mode === next;
    mode = next;
    for (const key of view) id(key).setAttribute("aria-pressed", String(key === next));
    const sameSize = !delta.size;
    if (next === "both") {
      draw(combined, delta.width, delta.height, fit || !sameSize, focus, sameView);
    } else {
      draw(page.svg, page.width, page.height, fit || !sameSize, focus, sameView);
    }
  }
  function step(n) {
    if (!parts?.length) return;
    if (mark === -1 && n < 0) mark = 0;
    mark = (mark + n + parts.length) % parts.length;
    // Show the actual old or new drawing when stepping. On an overlay
    // the two versions of a label can occupy exactly the same rectangle.
    show(mark < delta.removed.length ? "old" : "new",false,bounds(parts[mark]));
  }

  function labels() {
    const output = id("text");
    let total = 0;
    for (const [set, sign, cls] of [[delta.removed,"−","old"],[delta.added,"+","new"]]) {
      let used = 0;
      for (const part of set) {
        if (!part.startsWith("<text ")) continue;
        if (++used > 6) { ++total; continue; }
        // Read only the XML text, and put it into a text node. No HTML
        // interpolation, even if the schematic contains markup as a label.
        const start = part.indexOf(">") + 1;
        const raw = part.slice(start,-7).replaceAll("&lt;","<").replaceAll("&gt;",">").replaceAll("&amp;","&");
        const text = clean(raw);
        output.append(node("bdi", sign + " " + (text.length>72 ? text.slice(0,72)+"…" : text), cls));
      }
    }
    if (total) output.append(node("span",t.more + " " + total));
  }
  function compare() {
    discard();
    if (!second) {
      setNote();
      const first = primary.pages[+a.value];
      if (first?.svg) draw(first.svg,first.width,first.height,true);
      return;
    }
    if (!request) {
      id("status").textContent = "";
      id("status").className = "";
    }
    const left = primary.pages[+a.value], right = second.pages[+b.value];
    for (const el of id("pages").querySelectorAll("button")) {
      el.setAttribute("aria-pressed", String(a.value === b.value && el.value === a.value));
    }
    if ((!left && !right) || (left && !left.svg) || (right && !right.svg)) return fail(t.unavailable);
    try {
      delta = diff(left,right);
      parts = [...delta.removed,...delta.added];
      id("removed").textContent = t.old + " " + delta.removed.length;
      id("added").textContent = t.add + " " + delta.added.length;
      id("old").disabled = !left;
      id("new").disabled = !right;
      id("steps").hidden = !parts.length;
      const messages = [];
      if (!left || !right) messages.push((!left ? "A" : "B") + " · " + t.absent);
      if (delta.size) messages.push(t.size);
      if (delta.order) messages.push(t.order);
      if (delta.skipped) messages.push(t.skipped);
      else if (delta.raster) messages.push(t.raster);
      if (primary !== second && left?.name !== right?.name && left && right) {
        messages.push("A · " + clean(left.name || "—") + " → B · " + clean(right.name || "—"));
      }
      setNote(messages.join(" "), !parts.length);
      visible(["tools","footer"],true);
      labels();
      combined = overlay(delta);
      show("both",true);
      prepareReport(combined);
    } catch { fail(); }
  }
  function pair(i) {
    a.value = b.value = String(i);
    compare();
  }
  function setup(project, recoded = false) {
    // A user can pair sheets out of order, including missing tail sheets.
    // Decoding B again must not realign them by their numeric index.
    const selected = recoded && [a.value, b.value];
    id("status").textContent = "";
    id("status").className = "";
    second = project;
    // Conversion warnings describe whole files. Two sheets of A share one list.
    warnings = (primary.warnings || []).map(text => "A · " + clean(text));
    if (second !== primary) {
      for (const text of second?.warnings || []) warnings.push("B · " + clean(text));
    }
    name(b,project,"b");
    reset.hidden = !second || primary === second || primary.pages.length < 2;
    code.hidden = !second?.source || !second.encoding;
    if (!code.hidden) code.value = second.encoding;
    const pairs = id("pages");
    pairs.replaceChildren();
    pairs.hidden = true;
    while (a.options.length > primary.pages.length) a.remove(a.options.length-1);
    if (a.selectedIndex < 0) a.selectedIndex = 0;
    if (!project) return compare();
    if (project === primary) {
      b.selectedIndex = (a.selectedIndex+1) % project.pages.length;
      return compare();
    }
    // File pairs are aligned by ordinal, including any missing tail sheets.
    // The two selectors still allow manual pairing of reordered drawings.
    const length = Math.max(primary.pages.length, project.pages.length);
    if (length > 1) {
      pairs.hidden = false;
      pairs.append(node("span",t.pages));
      for (let i=0; i<length; i++) {
        const l = primary.pages[i], r = project.pages[i];
        if (!l) a.add(new Option(t.absent + " · " + (i+1),i));
        if (!r) b.add(new Option(t.absent + " · " + (i+1),i));
        const sign = !l ? "+" : !r ? "−" : !l.svg || !r.svg || l.skipped || r.skipped ? "?" :
          l.svg !== r.svg || l.name !== r.name ? "≠" : warnings.length ? "?" : "=";
        const btn = node("button", (i+1) + " " + sign);
        btn.type = "button";
        btn.value = i;
        btn.onclick = () => pair(i);
        pairs.append(btn);
      }
    }
    if (selected) {
      [a.value, b.value] = selected;
      return compare();
    }
    pair(Math.min(a.selectedIndex, length-1));
  }

  // A slow or invalid second file must never replace A, its DXF download,
  // or a more recent comparison. Keep the previous valid pair on failure.
  async function load(files, encoding = "auto") {
    if (!primary) return;
    request?.abort();
    const current = request = new AbortController();
    const source = files[0];
    const status = id("status");
    status.className = "";
    code.disabled = reset.disabled = true;
    try {
      const result = await window.splanSecond(files, encoding, primary.libreCAD, status, current);
      if (request !== current) return;
      status.textContent = "";
      if (result.error) {
        status.textContent = (source ? clean(source.name) + " · " : "") + result.error;
        status.className = "problem";
        return;
      }
      setup({...result, source, name:source.name}, encoding !== "auto");
    } finally {
      if (request === current) {
        request = null;
        code.disabled = reset.disabled = false;
      }
    }
  }
  function close() {
    if (!primary) return;
    request?.abort();
    request = null;
    code.disabled = reset.disabled = false;
    discard();
    visible(["bar","back"],false);
    dialog.classList.remove("comparing");
    heading.textContent = originalTitle;
    id("pages").replaceChildren();
    id("status").textContent = "";
    id("name-a").textContent = id("name-b").textContent = "";
    id("name-a").title = id("name-b").title = "";
    a.replaceChildren();
    b.replaceChildren();
    primary = second = draw = restore = null;
    warnings = [];
  }
  function open(project, selected, display, back) {
    primary = project;
    draw = display;
    restore = back;
    heading.textContent = t.title;
    dialog.classList.add("comparing");
    visible(["bar","back"],true);
    dialog.scrollTop = 0;
    name(a,primary,"a");
    a.selectedIndex = selected;
    setup(primary.pages.length > 1 ? primary : null);
    id("choose").focus();
  }
  file.onchange = () => {
    if (file.files.length) load(Array.from(file.files));
    file.value = "";
  };
  id("choose").onclick = () => file.click();
  reset.onclick = () => setup(primary);
  code.onchange = () => {
    const target = code.value;
    code.value = second.encoding;
    load([second.source],target);
  };
  for (const key of view) id(key).onclick = () => show(key);
  a.onchange = b.onchange = compare;
  id("back").onclick = () => { const back = restore; close(); back(); };
  id("next").onclick = () => step(1);
  id("prev").onclick = () => step(-1);
  button.textContent = t.print;
  button.onclick = () => window.print();
  button.hidden = !window.print;
  dialog.addEventListener("cancel", event => {
    if (!primary) return;
    event.preventDefault();
    id("back").click();
  });
  dialog.addEventListener("keydown", event => {
    if (primary && (event.ctrlKey || event.metaKey) && event.code === "KeyP") {
      event.preventDefault();
      if (!button.disabled) button.click();
    }
  });
  window.splanCompare = {open, load, close, fail:() => fail(), get active() { return Boolean(primary); }};
})();
