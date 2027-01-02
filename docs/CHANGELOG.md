# Changelog · История изменений

## 1.14.0

- The Windows ZIP now includes four themes for the offline viewer and DXF checker. Open Settings → Appearance to switch from Blue to Graphite, Classic or Mint. The EXE has a new icon.
- The viewer shows conversion warnings beside each file in comparisons and PDF reports. You can also save a separate DXF without frame objects and set a left binding margin for A3, A4 or Letter.
- В архиве для Windows обновили значок программы и добавили четыре темы в автономный просмотрщик и проверку DXF. В меню «Настройки» → «Оформление» доступны «Синий», «Графит», «Классика» и «Мята».
- При сравнении схем в просмотрщике и в отчёте PDF предупреждения конвертера теперь видны у каждого файла. Можно сохранить отдельную копию DXF без объектов рамки и задать поле для подшивки слева при печати на А3, А4 или Letter.

## 1.13.2

- Compare the two A4 document numbers using the zoom buttons under ESKD frame. The upper copy is intentionally rotated by 180°. Updated the sample number and the lineweights in the inventory and release stage boxes.
- Download a printable classroom kit with the offline viewer and DXF checker. The German guide now explains the search example and PowerShell commands, contributed by [faizmd26](https://github.com/OopsSec/splan2dxf/pull/30).
- В разделе «Рамка ЕСКД» добавили переходы к графам 26 и 2. В учебном листе А4 уточнили разделитель перед Э3 и толщину линий инвентарных граф и графы «Лит.». Поворот верхней надписи на 180° сохранён.
- В практикуме можно скачать комплект для занятий без интернета. В немецкой инструкции [faizmd26](https://github.com/OopsSec/splan2dxf/pull/30) уточнил пример поиска и запуск программы в PowerShell.

## 1.13.1

- Put the 34 mm sample next to the converter and grouped the Windows and offline downloads. On small screens, the file picker comes first.
- The A4 regression test now detects shifts in the designation cell, swapped label heights in DXF and changes to three stroke widths in PDF.
- Updated project links in the Windows guide and on the website. Reprint the classroom cards to use the new QR codes. Added an optional FreeCAD import test for both public DXF samples.
- На главной странице рядом с конвертером показали схему с размером 34 мм. На узком экране выбор файла доступен раньше, обе загрузки собраны вместе.
- В проверке учебного листа А4 отслеживаем границы графы 2, высоты обозначений в DXF и толщину трёх линий в PDF.
- Обновили ссылки на сайте и в инструкции для Windows. На карточках для занятий заменили QR-коды. Добавили проверку импорта двух открытых DXF в FreeCAD.

## 1.13.0

- Compare A0–A4 frames with a paper ESKD template. Zoom to missing strokes and see the projected ruler distance when fitting a sheet to paper. The offline viewer can now locate grouped and repeated parts.
- В просмотрщике можно сверить рамку А0–А4 с шаблоном ЕСКД и приблизить разрыв. При уменьшении листа линейка показывает расчётную длину на бумаге. В автономной версии появился переход к отдельным деталям из групп и повторов в перечне.

## 1.12.0

- Click a unique reference in the parts list to find it on its sheet. Return to the same row and filter entries by review reason. The offline DXF checker now includes 34 mm and 102 mm examples.
- Нажмите уникальное обозначение в перечне, чтобы найти деталь на схеме. Можно вернуться к той же строке и отобрать записи по причине проверки. В DXFCheck.html к примеру на 34 мм добавили лист А4 с расстоянием 102 мм.

## 1.11.0

- Choose sheets with checkboxes. Preview the parts list, filter entries that need review and open the corresponding drawing sheet. Excel now includes a Counts tab for per-sheet quantities.
- Отметьте нужные листы галочками. В перечне можно отобрать записи для проверки и перейти к нужному листу схемы. В Excel появилась вкладка «Количество» с отдельным подсчётом для каждого листа.

## 1.10.0

- Export component records to XLSX from the viewer or with `--xlsx`. Filter by sheet, missing references or duplicates. Labels stay text, including leading zeros.
- Выгружайте перечень элементов в Excel из просмотрщика или через `--xlsx`. Фильтры помогают найти пропуски и повторы обозначений на одном листе. Начальные нули сохраняются.

## 1.9.1

- Improved mobile downloads, viewer controls and DXF comparisons. Windows dialogs keep the beginning and end of long paths.
- Added optional [Authenticode signing](SIGNING.md#english) for local Windows builds. The published EXE is unsigned.
- На телефоне стало проще скачать DXF, просмотреть схему и сравнить файлы. В диалогах Windows видно начало и конец длинных путей.
- Добавили [подпись локальной сборки](SIGNING.md#русский) через SignTool. Опубликованный EXE пока без подписи.

## 1.9.0

- Select DXF sheets in the viewer or with `--sheets`. The viewer also exports a component CSV. Compare DXF units and per-type counts offline with `DXFCheck.html`.
- Fixed output name collisions during concurrent saves and kept the drawing centred when expanding the viewer.
- Добавили выбор листов для DXF в просмотрщике и через `--sheets`, выгрузку компонентов в CSV и автономное сравнение состава двух DXF в `DXFCheck.html`.
- Устранили конфликты имён при одновременном сохранении. При разворачивании просмотрщика центр чертежа остаётся на месте.

## 1.8.0

- Print at 1:1 or fit sheets to A4, A3 or Letter. Fixed blank pages on narrow sheets and kept sheet selections across SPL7 encoding changes.
- Frame parts now share `SP_FRAME`. The web guide can compare entity counts and units in two DXFs.
- Печать в исходном размере или на А4, А3 и Letter с заданными полями. Исправлены пустые страницы на узких листах и сброс выбора листов при смене кодировки SPL7.
- Элементы рамки перенесены на общий слой `SP_FRAME`. На сайте можно сравнить число объектов и единицы измерения двух DXF.

## 1.7.0

- DXF output now respects the Model paper size, chained cubic Béziers and hidden outlines on filled shapes.
- Fixed print selection during search, fitting rotated text, wheel zoom and failed file drops. Added a [printable A4 circuit](../examples/README.md#english).
- В DXF исправили размер бумаги на вкладке «Модель», составные кривые Безье и отключённые контуры залитых фигур.
- В просмотрщике исправили сброс диапазона печати, обрезку надписей, смещение при увеличении и обработку ошибок при перетаскивании файла. Добавили [учебную схему на А4](../examples/README.md#русский).

## 1.6.0

### English

- [Compare drawings](VIEWER.md#english) or two sheets from the same project. Inspect removed and added objects, jump between changes and print a PDF report. A second project uses a separate worker and keeps the first download intact.
- Open a folder in supported browsers. Filter by file or subfolder and step through the results. Only selected files are read.
- Added automated checks for duplicates, stacking order, missing sheets, failed replacements, text encoding and offline navigation. Prevented opening a stale result during a new conversion.

### Русский

- [Сравнивайте чертежи](VIEWER.md#русский) или два листа одного проекта. Добавлены подсветка удалённых и добавленных объектов, переход по изменениям и печать отчёта в PDF. Второй файл обрабатывается отдельно, ссылка на первый DXF сохраняется.
- В браузерах с поддержкой выбора папки можно искать по имени файла и подпапке и листать результаты. Читаются только выбранные чертежи.
- Добавлены тесты дубликатов, порядка отрисовки, отсутствующих листов, ошибок чтения, кодировки и навигации без сети. При загрузке новой схемы кнопка просмотра больше не открывает старый результат.

## 1.5.0

### English

- Open supported sPlan 7 projects (beta) in the browser and desktop converter. Mix `.spl7` and `.spl8` files in one folder. Override text encoding with Windows-1251 or Windows-1252.
- Use `SPlanViewer.html` offline. The standalone file includes the viewer, DXF converter and examples in three languages. Download it from the viewer page or extract it from the Windows ZIP.
- Verify [reading and rendering](SPLAN7.md#english) with legacy fixtures and an offline browser test covering text, DXF, search and PDF.

### Русский

- Добавлен [импорт sPlan 7](SPLAN7.md#русский) в браузере и настольной программе в режиме бета-тестирования. В одной папке можно обрабатывать `.spl7` и `.spl8`. Кодировку можно выбрать вручную.
- Для просмотра без сети нужен один файл `SPlanViewer.html`. Он включает конвертер и примеры, доступен на трёх языках. Его можно скачать со страницы просмотра или извлечь из архива Windows.
- Добавлены проверки чтения, смены кодировки, поиска, экспорта DXF и печати PDF без сети.

## 1.4.0

### English

- Read SPLAN80 document variable lists, sheet descriptions and guides. Check counts, metadata bounds, coordinates, Unicode and truncated records.
- Calibrate line ends against 240 samples in ABACOM Viewer. Keep code 3 arrowheads open and scale markers with pen width. Fix both demo projects for the vendor viewer.
- Preserve system text contrast on changing CAD backgrounds while keeping explicit colours.
- Search across named sheets, inspect conversion warnings and measure on paper with optional snapping. Print selected sheets or save a PDF through browser printing. A separate three-sheet demo exercises all three tools.

### Русский

- Добавлена поддержка списков переменных, описаний листов и направляющих SPLAN80. Проверяются счётчики, границы записей, координаты, Юникод и обрывы файла.
- По 240 образцам в ABACOM Viewer уточнены размеры окончаний с учётом толщины линии. У стрелок с кодом 3 удалены основание и заливка. Оба примера исправлены для просмотра в фирменной программе.
- Исправлен контраст системного цвета надписей при смене фона САПР. Явно заданные цвета сохранены.
- В браузере доступны поиск по именованным листам, предупреждения о конвертации и линейка с привязкой. Через диалог печати можно распечатать выбранные листы или сохранить PDF. Добавлен пример с тремя листами.

## 1.3.0

### English

- Open .spl8 sheets in the browser viewer, find visible labels, zoom, pan and save vector sheets as SVG. Large BMPs use bounded thumbnails. Conversion remains available when a preview exceeds its budget.
- Cancel slow reads and conversions. A previous ZIP keeps its instructions and warnings on retry.
- Select optional LibreCAD text and line styles in the browser or use `--librecad` with DXF and ZIP exports. The default AutoCAD styles are unchanged.
- Keep output sheet numbers sortable from 1,000 sheets, handle Unix symlinks followed by `..` and reject a missing `-o` value before another option.

### Русский

- Просмотр .spl8 в браузере с выбором листа, поиском видимых надписей, увеличением и перемещением схемы. Векторные листы можно скачать в SVG. Для крупных BMP используются миниатюры. Превышение лимита просмотра не мешает получить DXF.
- Чтение и конвертацию можно отменить. После ошибки у предыдущего архива остаются инструкции и предупреждения.
- В браузере и через параметр `--librecad` можно выбрать стили текста и линий для LibreCAD. Стандартный режим AutoCAD сохранён.
- Исправлены сортировка от 1000 листов и пути через символическую ссылку с `..` в Unix. Пропущенное значение `-o` перед другим параметром больше не создаёт постороннюю папку.

## 1.2.1

### English

- Export hollow and filled diamond line ends and reverse hollow triangles. Sizes are estimated. The tests cover both orientations, duplicate vertices, fill order and background masks.
- Give instructions for older drawings even if someone renamed a file with a legacy signature. Distinguish zero-byte input from a valid blank sheet.
- Share the same parser between desktop and browser with separate limits. Sort BMP entries in browser archives and keep the previous download available after an error.
- Add export guides in English, Russian and German and a reproducible SVG comparison.

### Русский

- Добавлены полые и закрашенные ромбы и обратные полые треугольники на концах линий. Размеры оценочные. Тесты проверяют оба направления, повторы вершин, порядок точек заливки и маски.
- Для старых файлов, включая переименованные, появилась подсказка о пересохранении. Файл нулевого размера теперь отличается в диагностике от допустимого пустого листа.
- Браузерная и настольная версии используют общий разбор схемы с разными лимитами. В браузере упорядочены BMP внутри архива и сохранена ссылка на предыдущий результат при ошибке.
- Добавлены инструкции по экспорту на трёх языках и воспроизводимый пример сравнения с конвертацией SVG.

## 1.2.0

### English

- Added `--zip` to package all sheets and shared images for transfer. Default drag and drop still writes individual DXFs.
- Added open circles and squares, filled squares, end bars, reverse arrows and a longer dashed pattern. Hollow arrows now have outlines. Marker sizing remains approximate.
- Fixed ambiguous component values, literal labels before groups, and unnamed sheet boundaries. Limited individual TEXT spans to 250 bytes in UTF-8 and UTF-16.
- Fixed viewport layer and DXF class counts. Marked planar splines, filtered collapsed paths and degenerate fills, and validated BMP headers, pixel bounds and compressed rows.
- Improved Windows multi-select and rollback after a late collision. `--quiet` prints complete lists of results and errors.

### Русский

- Добавлен режим `--zip` для пересылки листов и связанных изображений. При обычном перетаскивании по-прежнему создаются отдельные DXF.
- Добавлены пустые окружности и квадраты, закрашенные квадраты, поперечные засечки, обратные стрелки и длинный штрих. Исправлены контуры незакрашенных стрелок. Размеры маркеров остаются приблизительными.
- Исправлено чтение номиналов, подписей перед группами и границ безымянных листов. Текст каждого объекта TEXT ограничен 250 байтами в UTF-8 и UTF-16.
- Исправлены слой видового экрана, счётчики классов и признаки плоских сплайнов. Добавлены обработка вырожденных фигур и проверка заголовков, пиксельных данных и сжатых строк BMP.
- Исправлены множественный выбор и откат при конфликте файлов в Windows. Параметр `--quiet` выводит полный список результатов и ошибок.

## 1.1.1

### English

- Fixed literal angle brackets, caret and percent sequences, reflected labels and very long text.
- Fixed detection of unnamed sheets after a 104-byte footer.
- Improved Windows handling of long paths, filename collisions and the same input selected with different casing.
- Added reader boundary tests and end-to-end checks for literal formulas and reflected text. See [limits](LIMITS.md#english).

### Русский

- Исправлен перенос угловых скобок, знаков степени и процента, зеркальных и очень длинных надписей.
- Исправлено распознавание безымянного листа после 104-байтового окончания предыдущего листа.
- Улучшена обработка длинных путей и совпадающих имён в Windows. Разный регистр букв при повторном выборе одного файла больше не создаёт лишнюю копию.
- Добавлены тесты граничных значений, проверка формул и отражённого текста в готовом DXF. См. [лимиты](LIMITS.md#русский).

## 1.1.0

### English

- Added English and Russian interface messages, automatic language selection and `--lang en|ru`.
- Added a synthetic DXF verification suite and tests for identical drawing content across languages.
- Prepared the first open-source distribution with build instructions, an MIT license, checksums, and Windows and Linux CI.

### Русский

- Добавлены английский и русский интерфейсы с автоматическим выбором и параметром `--lang en|ru`.
- Добавлены синтетические тесты DXF и проверка одинакового содержимого чертежей при смене языка.
- Подготовлен первый открытый выпуск с инструкциями по сборке, лицензией MIT, контрольными суммами и проверками для Windows и Linux.

## 1.0.0

Initial local build with drag and drop, batch conversion, separate sheets and protection against overwriting existing drawings.

Первая локальная сборка с перетаскиванием файлов, пакетной обработкой, разделением листов и защитой от перезаписи существующих чертежей.
