# splan2dxf · Практикум / Quick lab / Kurzübung

[Русский](#русский) · [English](#english) · [Deutsch](#deutsch)

## Русский

[**Открыть практикум на телефоне**](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/) · [Задание для печати](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#worksheet) · [Размеры по ЕСКД](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#eskd) · [GitHub #17](https://github.com/OopsSec/splan2dxf/issues/17)

### В аудитории без интернета

Заранее скачайте [комплект для занятия (ZIP)](https://oopssec.github.io/splan2dxf/splan-lab-ru.zip). Распакуйте архив целиком и откройте `START.html` в браузере на компьютере. Ответы видны только на экране. Лист заданий можно распечатать для группы.

1. Откройте `indicator.spl8` в просмотрщике из комплекта. Измерьте расстояние между центрами клемм XT1 и XT2.
2. В `indicator-reference.pdf` найдите «Светодиод красный». Запишите обозначение детали.
3. Выгрузите схему в DXF. В программе проверки из комплекта сравните число объектов, надписей и групп с образцом `indicator-reference.dxf`.

### Дополнительная практика

Для второго задания можно открыть `variants.spl8` в том же просмотрщике.

1. **Проверьте масштаб.** На [листе А4](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#a4) нажмите «Линейка» и укажите центры зажимов XT1 и XT2. Должно получиться **102 мм**. Скачайте [indicator.dxf](https://oopssec.github.io/splan2dxf/indicator.dxf) и [проверьте состав DXF](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#indicator). В оригинале **162 объекта модели, 66 надписей и 11 групп**. Если есть САПР, сохраните копию в текстовом DXF и нажмите «Сравнить с копией». Даже при совпадении чисел сверьте геометрию и текст отдельно.

2. **Выберите два листа.** Откройте [пример](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#sheets). Нажмите «Выбрать листы», затем «Снять все». Отметьте лист 3, затем 1 и нажмите «Применить». В поле «Листы» появится `3,1`.

   - Нажмите «Выбранные листы (2) · ZIP». В архиве должны быть только `Sheet_003.dxf` и `Sheet_001.dxf`. Через «Печать / PDF» проверьте R1. Сначала должно быть **680 Ом**, затем **330 Ом**.
   - Откройте «Перечень» и найдите `R1`. Должны остаться две строки, по одной на лист. Скачайте «Excel · XLSX» и «CSV». На вкладке «Компоненты» и в CSV по **6 строк данных**. Поиск не влияет на выгрузку.

[Сообщить результат](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml). Достаточно названия САПР, версии и наблюдений. Отчёт публичный. Не прикладывайте личные чертежи.

## English

[**Open the mobile exercise**](https://oopssec.github.io/splan2dxf/splan-lab/) · [Print the worksheet](https://oopssec.github.io/splan2dxf/splan-lab/#worksheet) · [A4 dimensions](https://oopssec.github.io/splan2dxf/splan-lab/#eskd) · [GitHub #17](https://github.com/OopsSec/splan2dxf/issues/17)

### Offline lab

[Download the classroom pack (ZIP)](https://oopssec.github.io/splan2dxf/splan-lab-en.zip) before class. Extract the entire archive and open `START.html` in a desktop browser. The answers appear on screen only, so you can print the worksheet for students.

1. Open `indicator.spl8` in the included viewer. Measure the distance between the centres of terminals XT1 and XT2.
2. Search `indicator-reference.pdf` for “Светодиод красный” (red LED). Write down its reference.
3. Export the drawing as DXF. Use the included DXF checker to compare the entity, label and group counts with `indicator-reference.dxf`.

### Further practice

For the second exercise you can open `variants.spl8` in the same viewer.

1. **Check the scale.** Open the [A4 sheet](https://oopssec.github.io/splan2dxf/spl8-viewer/#a4), choose **Measure** and click the centres of terminals XT1 and XT2. Expect **102 mm**. Download [indicator.dxf](https://oopssec.github.io/splan2dxf/indicator.dxf) and [check the DXF](https://oopssec.github.io/splan2dxf/splan-to-dxf/#indicator). The original has **162 model entities, 66 labels and 11 groups**. If you have CAD software, save a copy as ASCII DXF and choose **Compare with a copy**. Check geometry and text separately even if the counts match.

2. **Pick two sheets.** Open the [three-sheet example](https://oopssec.github.io/splan2dxf/spl8-viewer/#sheets). Click **Choose sheets**, then **Clear**. Tick sheet 3, then sheet 1 and click **Apply**. The **Sheets** field should read `3,1`.

   - Click **Selected sheets (2) · ZIP**. Expect only `Sheet_003.dxf` and `Sheet_001.dxf`. In **Print / PDF**, R1 reads **680 Ω** then **330 Ω**.
   - Open **Parts list** and search for `R1`. Expect two rows, one per sheet. Download **Excel · XLSX** and **CSV**. The **Components** tab and the CSV each contain **6 data rows**. Search only affects the preview.

[Report your result](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml). Include the CAD program, version and observations. Reports are public. Omit private drawings.

## Deutsch

[**Übung auf dem Smartphone öffnen**](https://oopssec.github.io/splan2dxf/de/splan-uebung/) · [Arbeitsblatt drucken](https://oopssec.github.io/splan2dxf/de/splan-uebung/#worksheet) · [A4-Maße](https://oopssec.github.io/splan2dxf/de/splan-uebung/#eskd) · [GitHub #17](https://github.com/OopsSec/splan2dxf/issues/17)

### Übung ohne Internet

[Übungspaket (ZIP)](https://oopssec.github.io/splan2dxf/splan-lab-de.zip) vor dem Unterricht herunterladen. Das Archiv vollständig entpacken und `START.html` am PC im Browser öffnen. Die Lösungen erscheinen nur am Bildschirm. Das Arbeitsblatt kann für die Gruppe ausgedruckt werden.

1. `indicator.spl8` im mitgelieferten Viewer öffnen. Den Abstand zwischen den Mittelpunkten der Klemmen XT1 und XT2 messen.
2. In `indicator-reference.pdf` nach „Светодиод красный“ (rote LED) suchen und das Betriebsmittelkennzeichen notieren.
3. Den Schaltplan als DXF exportieren. Mit dem mitgelieferten DXF-Prüfer die Anzahl der Objekte, Texte und Gruppen mit den Werten aus `indicator-reference.dxf` vergleichen.

### Weitere Übungen

Für die zweite Aufgabe lässt sich `variants.spl8` im selben Viewer öffnen.

1. **Maßstab prüfen.** Auf dem [A4-Blatt](https://oopssec.github.io/splan2dxf/de/spl8-oeffnen/#a4) auf **Messen** klicken und die Mittelpunkte der Klemmen XT1 und XT2 markieren. Der Abstand beträgt **102 mm**. [indicator.dxf](https://oopssec.github.io/splan2dxf/indicator.dxf) herunterladen und [die DXF-Datei prüfen](https://oopssec.github.io/splan2dxf/de/splan-in-dxf/#indicator). Das Original enthält **162 Modellobjekte, 66 Texte und 11 Gruppen**. Falls ein CAD-Programm vorhanden ist, eine Kopie als ASCII-DXF speichern und **Mit Kopie vergleichen** wählen. Geometrie und Text auch bei gleichen Zahlen separat prüfen.

2. **Zwei Blätter auswählen.** Das [Beispiel mit drei Blättern](https://oopssec.github.io/splan2dxf/de/spl8-oeffnen/#sheets) öffnen. Auf **Blätter wählen** und dann auf **Leeren** klicken. Erst Blatt 3, dann Blatt 1 markieren und auf **Übernehmen** klicken. Im Feld **Blätter** steht `3,1`.

   - **Auswahl (2) · ZIP** wählen. Das ZIP-Archiv enthält nur `Sheet_003.dxf` und `Sheet_001.dxf`. Unter **Drucken / PDF** hat R1 zuerst **680 Ω**, dann **330 Ω**.
   - Die **Stückliste** öffnen und nach `R1` suchen. Es bleiben zwei Zeilen, eine pro Blatt. **Excel · XLSX** und **CSV** herunterladen. Das Tabellenblatt **Bauteile** und die CSV-Datei enthalten jeweils **6 Datenzeilen**. Die Suche ändert nur die Vorschau.

[Ergebnis melden](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml). CAD-Programm, Version und Beobachtungen genügen. Berichte sind öffentlich. Bitte keine vertraulichen Zeichnungen anhängen.
