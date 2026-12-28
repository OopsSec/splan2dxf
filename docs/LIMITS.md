# sPlan 8 → DXF · Limits / Лимиты

## English

These limits apply to the converter. A project must meet all of them at once. The number of records includes nested groups, hidden objects and implicit component labels. The 384 MiB estimate covers selected decoded data. Actual memory use can be higher, especially with large bitmaps.

| Per project unless specified | Limit |
| --- | ---: |
| Input file | 256 MiB |
| Sheets | 1–10,000 |
| Each side of a sheet | 1–100,000 mm |
| Total records | 1,000,000 |
| Nesting depth below the top level | 64 |
| Single string | 8,000,000 UTF-16 code units |
| Compressed image stream | 64 MiB |
| Extracted BMP | 64 MiB minus 4 bytes |
| Each side of a BMP | 1–100,000 pixels |
| Estimated decoded data | 384 MiB |
| Generated DXF sections per sheet, excluding the fixed template | 300 MiB |

- Long labels are divided into adjacent editable TEXT entities, each with at most 2,048 encoded bytes of text. Review their spacing and any font substitutions before printing.
- Keep BMP files next to the DXF when moving the drawing. Each sheet gets its own DXF. A failed project does not stop the other projects in the batch.
- A folder includes its top-level drawings only. Long names may be shortened to leave space for sheet numbers and collision suffixes. The converter tries up to 9,999 sets of names. Operating system, filesystem and free space limits still apply.
- If a file fails, check the sPlan version and the reported byte offset. For a bug report, please share a small, non-confidential reproduction in [Issues](https://github.com/aleksandrgapeev824/splan2dxf/issues).

## Русский

Это ограничения конвертера. Все они действуют одновременно. В общее число записей входят вложенные группы, скрытые объекты и служебные подписи компонентов. Бюджет 384 МиБ учитывает часть распакованных данных. Фактическое потребление памяти может быть выше, особенно при обработке больших изображений.

| Параметр одного проекта | Лимит |
| --- | ---: |
| Размер исходного файла | 256 МиБ |
| Число листов | 1–10 000 |
| Каждая сторона листа | 1–100 000 мм |
| Общее число записей | 1 000 000 |
| Глубина вложенности от верхнего уровня | 64 |
| Одна строка | 8 000 000 кодовых единиц UTF-16 |
| Сжатый поток одного изображения | 64 МиБ |
| Один извлечённый BMP | 64 МиБ минус 4 байта |
| Каждая сторона BMP | 1–100 000 пикселей |
| Расчётный объём декодированных данных | 384 МиБ |
| Формируемые секции DXF одного листа без постоянного шаблона | 300 МиБ |

- Длинные надписи делятся на соседние редактируемые объекты TEXT. На текст каждого объекта отводится до 2 048 байт после кодирования. Перед печатью проверьте интервалы и замену шрифтов.
- При переносе чертежа держите BMP рядом с DXF. Каждый лист сохраняется отдельно. Если один проект не удалось прочесть, обработка остальных файлов продолжится.
- При выборе папки обрабатываются файлы только на её верхнем уровне. Для номера листа и суффикса при совпадении имён программа может сократить длинное имя. Она проверяет до 9 999 вариантов. Действуют также ограничения ОС, файловой системы и свободного места.
- При ошибке проверьте версию sPlan и указанную в сообщении позицию в файле. В [Issues](https://github.com/aleksandrgapeev824/splan2dxf/issues) можно приложить небольшой пример без конфиденциальных данных.
