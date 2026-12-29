# Share splan2dxf · Поделиться · Weitergeben

[GitHub](https://github.com/aleksandrgapeev824/splan2dxf) · [Windows x64](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest) · [indicator.spl8](https://aleksandrgapeev824.github.io/splan2dxf/indicator.spl8) · [indicator.dxf](https://aleksandrgapeev824.github.io/splan2dxf/indicator.dxf)

[Preview image · Иллюстрация · Vorschaubild](../site/social.png) · [PNG 1200 × 630](https://aleksandrgapeev824.github.io/splan2dxf/social.png)

## SPL8 Viewer

[English](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/) · [Русский](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/) · [Deutsch](https://aleksandrgapeev824.github.io/splan2dxf/de/spl8-oeffnen/) · [PNG 1200 × 630](../site/viewer-card.png)

> Чем открыть .spl8, если sPlan под рукой нет? Выберите файл в браузере, найдите обозначение на листе и увеличьте нужную часть схемы. Попробуйте найти 330 в демонстрационном проекте. Чертёж остаётся на устройстве.
>
> https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#a4

> Open an sPlan 8 drawing in your browser. Try the example and search for 330, then save the sheet as SVG or get an editable DXF. Your file stays on your device.
>
> https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#a4

## Русский

[Карточка для занятия с QR-кодом](https://aleksandrgapeev824.github.io/splan2dxf/splan2dxf-ru.png) · [Векторный оригинал для печати на A5](splan2dxf-ru.svg)


> Как перевести схему из sPlan в DXF без промежуточного SVG? Откройте .spl8 или .spl7 (бета) в splan2dxf. В Автокаде можно менять подписи и перемещать обозначения вместе с ними. Схема остаётся на вашем устройстве. Для целой папки есть версия для Windows.
>
> https://aleksandrgapeev824.github.io/splan2dxf/ru/

Откройте **indicator.dxf** в САПР. Между центрами контактов **XT1** и **XT2** должно быть **102 мм**. Получилось изменить надпись **330**? [Поделитесь результатом](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) и укажите название и версию САПР. Прикладывать свой чертёж не нужно. [Предложить идею](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas).

## English

> Need to edit an ABACOM sPlan drawing in AutoCAD? splan2dxf converts .spl8 or .spl7 (beta) directly to DXF in your browser and keeps labels editable. Your drawing stays on your device. The Windows version can convert a whole folder at once.
>
> https://aleksandrgapeev824.github.io/splan2dxf/

Open **indicator.dxf** in your CAD editor. The **XT1** and **XT2** terminals should measure **102 mm** center to center. Can you edit the **330** label? [Share your result](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) with the name and version of your CAD software. No drawing is needed. [Suggest an idea](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas).

## Deutsch

> Einen Schaltplan aus sPlan in AutoCAD weiterbearbeiten? splan2dxf wandelt .spl8 oder .spl7 (Beta) direkt im Browser in DXF um. Die Beschriftungen bleiben editierbar, die Zeichnung bleibt auf Ihrem Gerät. Die Windows-Version verarbeitet auch ganze Ordner.
>
> https://aleksandrgapeev824.github.io/splan2dxf/de/

Öffnen Sie **indicator.dxf** in Ihrem CAD-Programm. Der Abstand zwischen den Mittelpunkten der Anschlüsse **XT1** und **XT2** sollte **102 mm** betragen. Lässt sich die Beschriftung **330** ändern? [Teilen Sie Ihr Ergebnis mit](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) und nennen Sie Programm und Version. Eine eigene Zeichnung ist dafür nicht nötig. [Idee vorschlagen](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas).

## DXF quick check · Проверка DXF · DXF-Prüfung

[English](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-dxf/#inspect) · [Русский](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#inspect) · [Deutsch](https://aleksandrgapeev824.github.io/splan2dxf/de/splan-in-dxf/#inspect) · [Reader tests / Сравнение](DXF-TOOLS.md#checks)

> Почему в одной программе схема открылась с надписями, а в другой пропали и надписи, и заливка? Мы проверили это на простом индикаторе. Один просмотрщик показал только 14 из 26 объектов. В самом DXF все восемь надписей остались. Нажмите «Проверить indicator.dxf» и попробуйте открыть этот же файл в вашей САПР. Напишите, в какой версии можно поменять 330 на 470 Ω и осталось ли между клеммами 34 мм.
>
> https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#inspect

### CAD File Converters & Interoperability

**[splan2dxf](https://github.com/aleksandrgapeev824/splan2dxf)** — Converts ABACOM sPlan 8 and supported sPlan 7 electrical schematics to editable DXF 2010 in millimetres. Includes a local browser viewer with sheet comparison and a Windows batch converter.

- Accepts `.spl8` and `.spl7` (beta) without an installed CAD application.
- Writes TEXT entities, layers and groups. Image exports include companion BMP files.
- Runs in the browser via WebAssembly, offline in standalone HTML or as a Windows x64 executable. MIT license.
- [Test drawing and expected results](https://github.com/aleksandrgapeev824/splan2dxf/tree/main/examples)
