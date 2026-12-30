### Review parts before exporting to Excel

[Try the three-sheet example](https://aleksandrgapeev824.github.io/splan2dxf/splan-to-excel/#sheets). Search for `R1` to see three different resistor values. Click a sheet number to check the drawing. In the offline viewer, click **Parts list**.

- **Choose sheets** sets the export order for DXF, Excel, CSV and printing. Search and filters only change the preview.
- The XLSX contains **Components** and **Counts**. Counts group matching references by letter prefix and value within each sheet. Blank quantities need review. Check packages and assembly variants before ordering.
- For a folder, run `SPlan8ToDXF.exe --xlsx -o out projects`. Dropping files onto the EXE still creates DXF.

Windows x64, unsigned EXE. SPL7 support is in beta. [Limits](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.11.0/docs/LIMITS.md#viewer) · [Verify the ZIP](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.11.0/docs/SIGNING.md#english)

### Проверка перечня до выгрузки в Excel

Откройте [пример на трёх листах](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-excel/#sheets) и найдите `R1`. Вы увидите три разных номинала. Нажмите номер листа, чтобы свериться со схемой. В автономном просмотрщике нажмите **Перечень**.

- Кнопка **Выбрать листы** задаёт порядок выгрузки в DXF, Excel, CSV и печати. Поиск и фильтры влияют только на просмотр.
- В Excel две вкладки. В «Компонентах» видна каждая запись. На вкладке «Количество» детали с одинаковой буквенной частью обозначения и значением посчитаны отдельно по каждому листу. Перед закупкой проверьте строки без количества, корпуса и варианты сборки.
- Для обработки папки запустите `SPlan8ToDXF.exe --xlsx -o out projects`. При перетаскивании на EXE по-прежнему создаётся DXF.

Windows x64, EXE без цифровой подписи. Поддержка SPL7 пока в бета-версии. [Ограничения](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.11.0/docs/LIMITS.md#viewer) · [Проверка архива](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.11.0/docs/SIGNING.md#русский)
