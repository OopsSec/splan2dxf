# Compatibility · Совместимость

[English](#english) · [Русский](#русский) · [Limits / Лимиты](LIMITS.md)

## English

### Before printing or sending

1. Open each DXF in the target CAD program. Check the paper dimensions and one known distance in model space. Model units are millimetres. The paper-space viewport is 1:1. Disable automatic fit when checking a print at the original scale.
2. Check labels with subscripts, Cyrillic, Greek and mathematical symbols. The converter uses editable Arial-based TEXT. Long labels may consist of several adjacent objects. Different fonts and FIT implementations can change spacing.
3. Compare arrowheads, connector dots, masking, fills and curves with a reference print. The converter does not infer an electrical netlist. Dash patterns, marker sizes, striped lines and sampled arcs can differ. A reader without WIPEOUT support may show wires under symbols. Zero-length paths and fills without area can be skipped with a warning.
4. If a drawing references images, send all adjacent generated BMPs or use `--zip`. Extract each ZIP into its own folder. The program reads supported Windows BMP payloads inside SPLAN80, including indexed, RGB, bitfield and RLE variants. A malformed or unsupported image stops export of that project.
5. A batch continues after an error. Check the summary. With `--quiet`, record the complete list of paths and warnings. Existing drawings are kept. On a late save conflict the converter attempts to undo its own new files and preserves modified files. Interrupted power or blocked deletion can leave files behind.

### What is tested

[Automated checks](../verification/README.md) read back generated drawings and archives. They verify a selection of geometry, text, metadata and error paths. Desktop AutoCAD and exact print fidelity require a separate visual check.

The output is DXF 2010 in UTF-8. Some GDAL versions assume Windows-1252 based on the legacy header. For GDAL 3.10, use `ogrinfo -oo ENCODING=UTF-8 -al drawing.dxf`. GDAL exposes a subset of the drawing. Counts need not match all DXF entities.

## Русский

### Перед печатью или отправкой

1. Откройте каждый DXF в нужной САПР. Сверьте формат бумаги и один известный размер в модели. Единицы измерения — миллиметры. Масштаб видового экрана на листе — 1:1. Для печати в натуральную величину отключите автоматическую подгонку.
2. Проверьте индексы, кириллицу, греческие буквы и математические символы. Надписи сохраняются как редактируемые объекты TEXT с заменой шрифта на Arial. Длинные подписи могут состоять из нескольких объектов. Интервалы зависят от шрифтов и реализации выравнивания FIT.
3. Сопоставьте стрелки, точки соединений, маски, заливки и дуги с образцом. Электрические связи автоматически не проверяются. Штрихи, размеры маркеров, полосатые линии и дуги по вершинам могут отличаться. В просмотрщиках без WIPEOUT провода могут просвечивать сквозь обозначения. Линии нулевой длины и заливки без площади могут пропускаться с предупреждением.
4. Пересылайте связанные BMP вместе с DXF или используйте `--zip`. Распаковывайте проекты в разные папки. Конвертер читает поддерживаемые варианты встроенных BMP Windows с палитрой, RGB, битовыми масками и RLE. При повреждённом или неподдерживаемом изображении экспорт проекта останавливается.
5. При ошибке одного проекта остальные обрабатываются дальше. Проверьте сводку. Параметр `--quiet` выводит полный список путей и ошибок. При конфликте имён программа пытается удалить только что созданные файлы и сохраняет изменённые. При аварийном выключении или блокировке удаления отдельные файлы могут остаться.

### Что проверяется

[Автоматические тесты](../verification/README.md) заново открывают чертежи и архивы, сверяют геометрию, надписи, служебные записи и обработку ошибок. Для проверки вида в настольном AutoCAD и качества печати нужен визуальный контроль.

Результат сохраняется в DXF 2010 с кодировкой UTF-8. Некоторые версии GDAL по старому полю заголовка выбирают Windows-1252. Для GDAL 3.10 используйте `ogrinfo -oo ENCODING=UTF-8 -al drawing.dxf`. GDAL читает часть типов объектов, поэтому количество записей может отличаться от общего числа объектов DXF.

## References · Источники

- [ABACOM sPlan 8 manual](https://www.abacom-online.de/PDF/sPlan80_UK.pdf) · [DXF discussion](https://forum.abacom-online.de/phpBB3/viewtopic.php?t=5773)
- [Autodesk DXF string encoding](https://help.autodesk.com/cloudhelp/2026/ENU/AutoCAD-DXF/files/GUID-2553CF98-44F6-4828-82DD-FE3BC7448113.htm) · [AcDbText::setTextString](https://help.autodesk.com/view/OARX/2026/ENU/?guid=OARX-RefGuide-AcDbText__setTextString_ACHAR_)
- [Microsoft BMP header](https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-bitmapfileheader) · [DIB pixel layout](https://learn.microsoft.com/en-us/windows/win32/api/wingdi/ns-wingdi-bitmapinfoheader) · [RLE compression](https://learn.microsoft.com/en-us/windows/win32/gdi/bitmap-compression)
- [GDAL DXF driver](https://gdal.org/en/stable/drivers/vector/dxf.html)
- Reference prints / Печатные образцы · [Software.pdf](https://github.com/fkrenn12/BLDC-Drive-6-sector-commutation/blob/main/sPlan/Software.pdf) · [Э1.png](https://github.com/Lapchik-RTC/doc/blob/main/%D0%AD1/%D0%AD1.png)
