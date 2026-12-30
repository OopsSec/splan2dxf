### Export a component list to Excel

Open the [three-sheet example](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-excel/#sheets) or drop a drawing into `SPlanViewer.html` offline. Click **Excel · XLSX** below the drawing. Leave `*` in **Sheets** for all sheets or enter `3,1` for six rows from this example.

- Filter **Review** to find blank or repeated references within a sheet. Check assembly variants and quantities before ordering.
- References and values stay text, including leading zeros. Hidden fields stay blank.
- For a folder, run `SPlan8ToDXF.exe --xlsx -o out projects`. Drag and drop onto the EXE still produces DXF.

Windows x64, unsigned EXE. SPL7 support is in beta. [Limits](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.10.0/docs/LIMITS.md#viewer) · [Verify the ZIP](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.10.0/docs/SIGNING.md#english)

### Перечень элементов в Excel

Откройте [пример на трёх листах](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-excel/#sheets) или перетащите свою схему в автономный `SPlanViewer.html`. Под схемой нажмите **Excel · XLSX**. Для всех листов укажите `*` в поле «Листы». Введите `3,1`, чтобы получить шесть строк из примера.

- В столбце «Проверка» отфильтруйте пустые и повторяющиеся на одном листе обозначения. Перед закупкой сверьте варианты сборки и количество деталей.
- Обозначения и номиналы сохраняются как текст, включая начальные нули. Скрытые поля остаются пустыми.
- Для обработки папки запустите `SPlan8ToDXF.exe --xlsx -o out projects`. При перетаскивании на EXE по-прежнему создаётся DXF.

Windows x64, EXE без цифровой подписи. Поддержка SPL7 пока в бета-версии. [Ограничения](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.10.0/docs/LIMITS.md#viewer) · [Проверка архива](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.10.0/docs/SIGNING.md#русский)
