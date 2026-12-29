### A4 schematic and printing fixes / Схема А4 и исправления печати

[Open the example](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#a4) · [Открыть схему](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#a4) · [Beispiel öffnen](https://aleksandrgapeev824.github.io/splan2dxf/de/spl8-oeffnen/#a4) · [PDF](https://aleksandrgapeev824.github.io/splan2dxf/indicator.pdf)

Download and extract `SPlan8ToDXF_Win64.zip`. Drop files onto `SPlan8ToDXF.exe` or open `SPlanViewer.html` offline. The Windows executable is unsigned.

- DXF Model uses the sheet size. Multi-segment Bézier curves export as splines. Filled shapes respect hidden outlines.
- The viewer keeps the print range during searches, fits rotated labels and zooms around the pointer. A failed drop shows an error and preserves the previous download.
- The A4 example has 66 editable labels. Measure 102 mm between XT1 and XT2.

### Русский

Распакуйте `SPlan8ToDXF_Win64.zip`. Перетащите схемы на `SPlan8ToDXF.exe` или откройте `SPlanViewer.html` без интернета. EXE без цифровой подписи.

- На вкладке «Модель» используется размер исходного листа. Составные кривые Безье сохраняются как сплайны. У фигур с заливкой учитывается отключение контура.
- Поиск сохраняет диапазон печати и показывает повёрнутые надписи целиком. Колесо мыши меняет масштаб вокруг курсора. При ошибке открытия остаётся доступен предыдущий результат.
- На учебном листе А4 можно отредактировать 66 надписей. Между центрами зажимов XT1 и XT2 должно быть 102 мм.

[Tests / Проверки](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.7.0/docs/COMPARISON.md#checks) · [Support / Помощь](https://github.com/aleksandrgapeev824/splan2dxf/blob/main/SUPPORT.md)
