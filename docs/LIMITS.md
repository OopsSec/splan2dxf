# sPlan 7 / 8 → DXF · Limits / Лимиты

## English

The standalone HTML has the same limits as the online viewer, including 16 MiB and 100 sheets per project.

These are the desktop limits. The [browser converter](../site/README.md#english) has lower limits. A project must meet all of them at once. The number of records includes nested groups, hidden objects and implicit component labels. The 384 MiB estimate covers selected decoded data. Actual memory use can be higher, especially with large bitmaps.

| Per project unless specified | Limit |
| --- | ---: |
| Input file | 256 MiB |
| Sheets | 1–10,000 |
| Each side of a sheet | 1–100,000 mm |
| Total records | 1,000,000 |
| Nesting depth below the top level | 64 |
| SPLAN70 short text / sheet name | 255 / 30 bytes |
| SPLAN80 string | 8,000,000 UTF-16 code units |
| Compressed image stream | 64 MiB |
| Extracted BMP | 64 MiB minus 4 bytes |
| Each side of a BMP | 1–100,000 pixels |
| Estimated decoded data | 384 MiB |
| Generated DXF sections per sheet, excluding the fixed template | 300 MiB |

- Long labels are divided into adjacent editable TEXT entities, each with at most 250 bytes of text in each of UTF-8 and UTF-16 after escaping. Review their spacing and any font substitutions before printing.
- Keep BMP files next to the DXF when moving the drawing. Each sheet gets its own DXF. A failed project does not stop the other projects in the batch.
- The optional `--zip` applies the same limits per input. It includes all sheets by default. With [`--sheets`](CLI.md#english) it keeps the selected sheets and one copy of each BMP they reference. Sheet selection does not raise the input limits. Extract each project into its own folder.
- A folder includes its top-level drawings only. Long names may be shortened to leave space for sheet numbers and collision suffixes. The converter tries up to 9,999 sets of names. Operating system, filesystem and free space limits still apply.
- If a file fails, check the sPlan version and the reported byte offset. For a bug report, please share a small, non-confidential reproduction in [Issues](https://github.com/OopsSec/splan2dxf/issues).

## Русский

Для автономного HTML действуют те же ограничения, что и для сайта, включая 16 МиБ и 100 листов на проект.

Это ограничения настольного конвертера. У [браузерной версии](../site/README.md#русский) они ниже. Все они действуют одновременно. В общее число записей входят вложенные группы, скрытые объекты и служебные подписи компонентов. Бюджет 384 МиБ учитывает часть распакованных данных. Фактическое потребление памяти может быть выше, особенно при обработке больших изображений.

| Параметр одного проекта | Лимит |
| --- | ---: |
| Размер исходного файла | 256 МиБ |
| Число листов | 1–10 000 |
| Каждая сторона листа | 1–100 000 мм |
| Общее число записей | 1 000 000 |
| Глубина вложенности от верхнего уровня | 64 |
| Короткая строка / имя листа SPLAN70 | 255 / 30 байт |
| Строка SPLAN80 | 8 000 000 кодовых единиц UTF-16 |
| Сжатый поток одного изображения | 64 МиБ |
| Один извлечённый BMP | 64 МиБ минус 4 байта |
| Каждая сторона BMP | 1–100 000 пикселей |
| Расчётный объём декодированных данных | 384 МиБ |
| Формируемые секции DXF одного листа без постоянного шаблона | 300 МиБ |

- Длинные надписи делятся на соседние редактируемые объекты TEXT. На текст каждого объекта отводится до 250 байт после экранирования в каждой из кодировок UTF-8 и UTF-16. Перед печатью проверьте интервалы и замену шрифтов.
- При переносе чертежа держите BMP рядом с DXF. Каждый лист сохраняется отдельно. Если один проект не удалось прочесть, обработка остальных файлов продолжится.
- В режиме `--zip` действуют те же ограничения. По умолчанию в архив входят все листы. С [`--sheets`](CLI.md#русский) в него попадут только выбранные листы и по одной копии нужных им BMP. Лимиты чтения действуют на исходный проект целиком. Распаковывайте разные проекты в отдельные папки.
- При выборе папки обрабатываются файлы только на её верхнем уровне. Для номера листа и суффикса при совпадении имён программа может сократить длинное имя. Она проверяет до 9 999 вариантов. Действуют также ограничения ОС, файловой системы и свободного места.
- При ошибке проверьте версию sPlan и указанную в сообщении позицию в файле. В [Issues](https://github.com/OopsSec/splan2dxf/issues) можно приложить небольшой пример без конфиденциальных данных.

## Viewer

[Open the viewer](https://oopssec.github.io/splan2dxf/spl8-viewer/) · [Открыть просмотрщик](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/)

Preview is optional. A sheet can still be downloaded as DXF when the viewer skips it. Search covers visible labels on all previewable sheets by default. Uncheck All sheets to search the current sheet only. Sheet names are shown up to 80 characters and never used for output paths. When DXF splits a label into several TEXT objects, the viewer and SVG keep each original line of up to 2,048 Unicode code points together. You can search across those splits. Search longer lines one fragment at a time. SVG download is available for vector-only sheets. The browser draws the converted DXF. Check line patterns, fonts and print scale in the target application.

Возможность скачать DXF сохраняется, если просмотр пропустил лист. Поиск по умолчанию охватывает видимые надписи всех доступных для просмотра листов. Снимите флажок «Все листы» для поиска по текущему. Названия листов сокращаются до 80 символов и не влияют на пути файлов. Если при экспорте в DXF надпись разбилась на несколько объектов TEXT, просмотрщик и SVG сохраняют каждую исходную строку до 2048 символов Unicode целиком. Поиск находит и слова на стыке фрагментов. Более длинные строки ищите по частям. SVG можно скачать для листа без растровых вставок. Браузер показывает схему по результату конвертации в DXF. Перед печатью проверьте масштаб, штриховку и шрифты в нужной программе.

The ruler measures paper coordinates. It can snap to the nearest line vertex or circle centre within 9 screen pixels. Hold Alt or disable Snap for a free point. The Y axis points up. The viewer requests the original sheet size for print. A selection containing a missing preview or a dimension above 5,080 mm is blocked. For mixed paper sizes, print each format separately and verify a known distance. PDF output uses preview images. The CAD download retains the original BMPs.

Линейка измеряет расстояния на листе. Привязка выбирает ближайшую вершину линии или центр окружности в радиусе 9 экранных пикселей. Удерживайте Alt или выключите привязку для свободного выбора точки. Ось Y направлена вверх. При печати запрашивается исходный размер бумаги. Печать выбранного набора блокируется, если отсутствует предпросмотр или сторона листа превышает 5080 мм. Разные форматы печатайте отдельно и сверяйте известный размер. В PDF попадают изображения из предпросмотра. В архиве DXF сохраняются исходные BMP.

| Preview budget / Лимит просмотра | Limit / Значение |
| --- | --- |
| Entities per sheet / Объектов на лист | 12,000 |
| DXF entity records and SVG per sheet / Записи объектов DXF и SVG на лист | 4 MiB each |
| SVG per project / SVG на проект | 8 MiB |
| Component CSV per selection / CSV компонентов для выбранных листов | 8 MiB |
| XLSX component records per workbook, viewer and CLI / Записей компонентов в книге XLSX, просмотрщик и CLI | 20,000 |
| Uncompressed XML per XLSX worksheet, metadata charged to the first / Несжатый XML на вкладку XLSX, метаданные входят в лимит первой вкладки | 16 MiB |
| UTF-16 code units per cell / Единиц UTF-16 на ячейку | 32,767 |
| Bitmap placements / Растровых вставок | 256 |
| Embedded bitmap data before Base64 / Данные картинок до Base64 | 3 MiB |
| Displayed bitmap pixels / Пикселей растров в просмотре | 4,194,304 |

The viewer accepts a subset of uncompressed BMPs. Large 24/32-bit images can use PNG thumbnails up to 800 pixels on the longer side. Unsupported or over-budget images have dashed placeholders. The exported ZIP retains the original BMP files.

Просмотрщик поддерживает часть несжатых BMP. Для крупных 24- и 32-битных изображений создаются PNG-миниатюры до 800 пикселей по длинной стороне. Неподдерживаемые вставки и изображения сверх лимита обозначены пунктирными рамками. ZIP сохраняет оригинальные BMP.
