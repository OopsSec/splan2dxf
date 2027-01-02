# Printing and comparing sPlan drawings · Печать и сравнение схем sPlan

[English](#english) · [Русский](#русский) · [Deutsch](QUICKSTART.de.md) · [Checks / Проверки](#checks)

## English

**Find a component** · Enter `R1` and turn on **Exact** to skip `R10` and `R11`. Use **Aa** to distinguish `mA` from `MA`. When the reference and value are both visible as single labels on the same component, finding either shows the other beside the counter. If two parts on one sheet are both labelled `R1`, click one in **Parts list**. Use ↑ and ↓ beside the counter to switch between those parts. The list treats `R1` and ` r1 ` as duplicates, just like Excel. The viewer shows each original spelling. Click **Parts list** to return to the original row.

**Switch sheets** · Use the sheet selector to return to the same area at the same zoom. Going back from **Compare** also restores your search result. Click **Fit** to see the whole sheet. Loading another file resets all views.

**[Export selected sheets](PRACTICE.md#english)**. Click **Choose sheets**, clear the selection, tick sheets in export order and click **Apply**. The same selection controls DXF, PDF, XLSX and CSV. You can also enter `3,1`, leave the field blank for the current sheet or enter `*` for all. Repeated numbers count once, in order of first appearance. The full-project download is separate.

**[Export to Excel](https://oopssec.github.io/splan2dxf/splan-to-excel/)**. The Excel page opens the list for all sheets. Save XLSX or CSV immediately. The first click on a reference, sheet number or **View drawing** starts drawing conversion. If you cancel it or DXF export fails, you can still use the list. In the viewer or `SPlanViewer.html`, click **Parts list**. If any rows need review, use **Needs review only** or choose a reason such as **Duplicate reference**. The number beside each reason counts rows by their first warning. Other warnings stay visible on the same row. Click a sheet number to see the whole drawing. In the [three-sheet example](https://oopssec.github.io/splan2dxf/splan-to-excel/#sheets), click the underlined R1 on sheet 2 to highlight the reference above the 470 Ω resistor. Click **Parts list** to return to the row. In the [web viewer](https://oopssec.github.io/splan2dxf/spl8-viewer/) and [current standalone HTML](https://oopssec.github.io/splan2dxf/SPlanViewer.html), choose a reference within a group. Groups show up to 12 references at a time. Search for one to open its page. Repeats on a sheet are numbered in file order. If a reference has no link, use the sheet number. XLSX and CSV include all records on the selected sheets, even when a filter is active.

- **Components** and CSV show one row per component record. Hidden fields stay blank. Plain lines and text have no component record. The Excel **Review** column flags missing and repeated references on the same sheet, ignoring case and surrounding spaces.
- **Counts** groups references like R1 and R2 by exact letter prefix and value on each sheet. A dash in the preview or a blank quantity in Excel means the record needs review. Check packages and assembly variants before ordering.

### Check a paper frame

[Open the A4 example](https://oopssec.github.io/splan2dxf/spl8-viewer/#frame) or choose an sPlan file and expand **ESKD frame** below the drawing. The templates follow [GOST R 2.104-2023, §5 and Appendix B](https://normadocs.ru/gost_r_2.104-2023) for paper schematics. The first sheet defaults to Form 1 (185 × 55 mm). Later sheets default to Form 2a (185 × 15 mm) and can also use Form 1. A4 needs portrait orientation. On A0–A3 the title block sits at the bottom right in either orientation.

- On portrait A4 with Form 1, use **Zoom to box 26** and **Zoom to box 2**. Compare the two document numbers yourself. The top left copy is rotated by 180° under GOST R 2.104-2023, table 1. The buttons show the expected areas even if an entry is missing.
- Green strokes follow the inner frame, the title block outline and box 2 for the drawing designation. Each button shows the total unmatched length along that line in millimetres. Click to see the first gap. For more than 64 gaps on one line, the entire line appears dashed.
- The viewer matches straight solid strokes from the converted preview. It ignores white strokes, curves and bitmap data. The 0.01 mm threshold is a software setting. Check masks, line weights, lettering, other boxes and entries manually. Electronic documents may omit the frame under §5.6. The overlay never changes downloads or printouts.

### Print size

The [standalone viewer on the site](https://oopssec.github.io/splan2dxf/SPlanViewer.html) and the web viewer offer a left binding allowance for A3, A4 and Letter. Leave it at zero if the sheet already has a binding margin. The Windows bundle includes this option and the separate DXF download without frame objects from v1.14.0 onward.

When fitting reduces the active sheet, **Measure** estimates the printed length next to the drawing distance. In the A4 example, XT1 to XT2 measures 102 mm. With A4 and 5 mm margins, expect 97.14 mm with no extra binding allowance or 89.86 mm with 15 mm extra on the left. Use **Original** and print at 100% to keep the sheet size. [Report a paper measurement](https://github.com/OopsSec/splan2dxf/discussions/20).

**[Print to PDF](https://oopssec.github.io/splan2dxf/splan-to-pdf/)** from the single drawing view. Keep the original size or choose paper and a minimum margin of 0–50 mm. The scale applies to the PDF only. For multiple sheets, enter the print order, e.g. `3,1–2`. The viewer keeps these settings when you change the text encoding. Check the scale again in the print dialog.

**Conversion warnings** appear beside the file letter in the comparison and its PDF. Each warning applies to the entire file. If the counts are zero, check these warnings before relying on a match. Use the website, a fresh copy of [SPlanViewer.html](https://oopssec.github.io/splan2dxf/SPlanViewer.html) or the Windows bundle from v1.14.0 onward.

**[Try the comparison](https://oopssec.github.io/splan2dxf/spl8-viewer/#compare)**. The example shows a 330 Ω resistor in A and 470 Ω in B. Press the right arrow twice to see the original label and its replacement in their actual positions. Click **Changes** to return to the overlay.

[![Two versions of the example circuit with 330 Ω replaced by 470 Ω](review-en.png)](https://oopssec.github.io/splan2dxf/spl8-viewer/#compare)

1. Open the original drawing A in the [viewer](https://oopssec.github.io/splan2dxf/spl8-viewer/) or `SPlanViewer.html`. Click **Compare**.
2. Choose a second sheet in the same project or drop another file as B. Each project has its own [browser limits](LIMITS.md#viewer). For sPlan 7 check the encoding in A before entering comparison. B has a separate encoding selector.
3. For different files, the numbered buttons initially match sheets by position. Use the two selectors if sheets were reordered. The signs = and ≠ compare the preview and sheet name. A plus or minus indicates a missing sheet on one side. A question mark means a preview is missing or incomplete, or the previews match but a file has warnings.
4. Removed drawing objects appear in dashed red, additions in blue. Unchanged objects fade into the background. When two objects coincide, the added object can cover the removed one. Use the arrows or switch between **A** and **B**. The two label lists show up to six removed and six added text snippets per sheet.
5. **Print comparison / PDF** prints a review of the selected pair, including the overlay and labels. This report is for review, with no physical scale guarantee. **Back** or Escape returns to the original drawing and its DXF. To export B separately, open it as a new drawing.

**Open folder** appears when the browser provides a directory picker. Browsers may call the selection an upload. The app lists matching names from the selected directory and its subfolders in memory. Only a selected drawing is read. The arrow buttons beside the file name follow the filtered list. **Close list** clears that list. Reload the page to clear the current drawing as well. Use the Windows EXE for batch export. It processes only the top level of a dropped folder.

### What the counts mean

The comparison pairs identical preview primitives one for one, including position, colour, style and text. Two coincident wires count twice. Editing or moving a component can change several primitives. Reversing the endpoints of a line can register as a change. The coordinates are aligned at the top left, measured in millimetres on paper. Different sheet sizes, drawing order and missing sheets are flagged separately.

These checks cover the visible preview. They cannot establish electrical equivalence, verify hidden attributes, or rule out changes below rendering precision. Bitmaps use the generated preview, which may be reduced or missing. Inspect originals for critical details, especially where a mask overlaps other graphics. A failed read of B keeps the previous valid pair. Verify both names before printing.

## Русский

**Как найти компонент** · Введите `R1` и нажмите **Целиком**, чтобы пропустить `R10` и `R11`. Для различения `мА` и `МА` включите **Aa**. Если обозначение и номинал детали видны на схеме как две отдельные подписи, при поиске одной рядом со счётчиком появится вторая. Если на одном листе два резистора `R1`, нажмите на один из них в перечне. Переключайтесь между ними стрелками ↑ и ↓ рядом со счётчиком. Как и в Excel, `R1` и ` r1 ` считаются повторами. На схеме сохраняется исходное написание. Нажмите **Перечень**, чтобы вернуться к исходной строке.

**Как вернуться к детали** · Выберите прежний лист в списке над схемой. Просмотрщик вернёт тот же участок и масштаб. После выхода из сравнения сохранится и подсветка найденной детали. Чтобы увидеть лист целиком, нажмите **Вписать**. При загрузке нового файла все листы снова открываются целиком.

**[Выгрузка выбранных листов](PRACTICE.md#русский)**. Нажмите **Выбрать листы**, затем **Снять все**. Отметьте листы в нужном порядке и нажмите **Применить**. Выбор общий для DXF, PDF, XLSX и CSV. Можно ввести номера вручную, например `3,1`. Пустое поле означает текущий лист, `*` выбирает все. Из повторяющихся номеров учитывается первый. Весь проект можно скачать отдельно.

**[Выгрузка в Excel](https://oopssec.github.io/splan2dxf/ru/splan-v-excel/)**. Страница Excel сразу открывает перечень по всем листам. Можно сохранить XLSX или CSV. Чтобы построить чертёж, нажмите обозначение, номер листа или **К схеме**. При отмене или ошибке построения DXF таблица останется доступна. В просмотрщике на сайте или в `SPlanViewer.html` нажмите **Перечень**. Если есть замечания, включите **Только на проверку** или выберите причину, например **Повтор обозначения**. Число рядом с причиной показывает, у скольких строк она указана первой. Остальные замечания видны в самой строке. Номер листа открывает всю схему. В [примере на трёх листах](https://oopssec.github.io/splan2dxf/ru/splan-v-excel/#sheets) нажмите подчёркнутое R1 на втором листе. Над резистором 470 Ом подсветится обозначение. Кнопка **Перечень** вернёт вас к строке. На [сайте](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/) и в [актуальном автономном HTML](https://oopssec.github.io/splan2dxf/SPlanViewer.html) можно выбрать деталь внутри группы. В строке видно до 12 обозначений за раз. Введите нужное в фильтре, чтобы перейти к нему. Повторы на одном листе пронумерованы в порядке записей в файле. Если ссылки нет, нажмите номер листа. В XLSX и CSV попадут все записи выбранных листов при любом фильтре.

- На вкладке **Компоненты** и в CSV каждая запись занимает отдельную строку. Скрытые поля остаются пустыми. Символы из отдельных линий и текста в перечень не попадают. В Excel столбец **Проверка** отмечает пропуски и повторы обозначений на одном листе без учёта регистра и пробелов по краям.
- Вкладка **Количество** объединяет позиции на одном листе, если буквенная часть обозначения и значение совпадают в точности. Например, R1 и R2 с одинаковым номиналом попадут в одну строку. Прочерк в просмотрщике или пустая ячейка количества в Excel означают, что запись требует проверки. Перед заказом сверьте корпуса и варианты сборки.

### Проверка рамки перед печатью

[Откройте пример А4](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#frame) или загрузите схему sPlan и раскройте «Рамка ЕСКД» под чертежом. Шаблоны для бумажных схем основаны на [ГОСТ Р 2.104-2023, раздел 5 и приложение Б](https://normadocs.ru/gost_r_2.104-2023). Для первого листа предлагается форма 1 (185 × 55 мм), для последующих — форма 2а (185 × 15 мм). На последующих листах можно выбрать и форму 1. Для А4 нужна книжная ориентация. На А0–А3 основную надпись проверяем внизу справа при обеих ориентациях.

- На книжном А4 с формой 1 нажмите «Приблизить графу 26», затем «Приблизить графу 2». Сверьте обозначения документа вручную. По таблице 1 ГОСТ Р 2.104-2023 вверху слева обозначение повёрнуто на 180°. Кнопки показывают место графы, даже если она пустая.
- Зелёным выделены найденные участки внутренней рамки, контура основной надписи и графы 2 с обозначением документа. На каждой кнопке указана суммарная длина ненайденных участков одной линии в миллиметрах. Нажатие приближает первый разрыв. Если разрывов больше 64, пунктиром отмечается вся линия.
- Программа сверяет прямые сплошные линии в преобразованной схеме. Белые линии, кривые и растровые изображения пропускает. Порог 0,01 мм служит для распознавания координат. Толщины линий, перекрытия масками, шрифты, остальные графы и их заполнение проверьте вручную. В электронном документе рамку допускается опускать на условиях п. 5.6. Подсветка остаётся только на экране.

### Размер при печати

На сайте и в [автономном просмотрщике с сайта](https://oopssec.github.io/splan2dxf/SPlanViewer.html) для А3, А4 и Letter есть дополнительный отступ слева. Если на схеме уже оставлено место под подшивку, оставьте 0. В архиве для Windows это поле и выгрузка отдельной копии DXF без рамки доступны с версии 1.14.0.

Если выбранный лист уменьшается, «Линейка» показывает рядом с размером на схеме расчётную длину на бумаге. В примере А4 между XT1 и XT2 ровно 102 мм. На А4 с полями 5 мм ожидается 97,14 мм при нулевой подшивке и 89,86 мм при дополнительном отступе 15 мм слева. Чтобы сохранить размер листа, выберите «Исходная» и печатайте при 100 %. [Поделиться замером на бумаге](https://github.com/OopsSec/splan2dxf/discussions/20).

**[Печать в PDF](https://oopssec.github.io/splan2dxf/ru/splan-v-pdf/)** доступна при просмотре чертежа. Оставьте исходный размер или задайте формат бумаги и минимальные поля от 0 до 50 мм. Масштаб DXF сохранится. Для нескольких листов укажите порядок печати, например `3,1–2`. Он сохраняется при смене кодировки. Сверьте масштаб в окне печати.

**Предупреждения конвертера** в окне сравнения и в PDF помечены буквой файла. Они относятся ко всему файлу. Даже при нулевых счётчиках проверьте, все ли элементы удалось прочитать. Проверяйте на сайте, в свежем [SPlanViewer.html](https://oopssec.github.io/splan2dxf/SPlanViewer.html) или в архиве для Windows начиная с версии 1.14.0.

**[Открыть пример сравнения](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#compare)**. На схеме A резистор подписан «330 Ω», на схеме B — «470 Ω». Дважды нажмите стрелку вправо. Сначала увидите старую надпись, затем новую на том же месте. Кнопка **Изменения** вернёт совмещённый вид.

[![Сравнение двух вариантов индикатора с заменой 330 Ом на 470 Ом](review-ru.png)](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#compare)

1. Откройте исходную схему A в [просмотрщике](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/) или в `SPlanViewer.html`. Нажмите **Сравнить**.
2. Выберите второй лист того же проекта или перетащите в окно другой файл B. [Лимиты браузера](LIMITS.md#viewer) применяются к каждому проекту отдельно. Для sPlan 7 проверьте кодировку A до начала сравнения. У файла B свой переключатель кодировки.
3. При сравнении файлов кнопки с номерами сопоставляют листы по порядку. Если листы переставлены, выберите нужные вручную. Знаки = и ≠ учитывают вид листа и его имя. Плюс или минус означает, что у одного из файлов такого листа нет. Знак вопроса означает, что предпросмотр отсутствует, неполон или совпал при наличии предупреждений.
4. Удалённые объекты отмечены красным пунктиром, добавленные — синим. Остальная схема приглушена. Если объекты расположены друг над другом, новая версия может перекрыть старую. Переключайтесь между **A** и **B** или переходите по изменениям стрелками. Под схемой показано до шести фрагментов текста каждого вида.
5. Нажмите **Отчёт / PDF** для печати выбранной пары с подсветкой и подписями. Масштаб в отчёте не сохраняется. Кнопка **Назад** или Escape вернёт вас к исходному чертежу и его DXF. Для отдельного экспорта B откройте его как новый чертёж.

**Открыть папку** доступно в браузерах с поддержкой выбора каталога. В системном окне браузера действие может называться «Загрузить». Просмотрщик хранит список имён из папки и подпапок в памяти вкладки. Содержимое читается только при открытии выбранной схемы. Стрелки рядом с именем файла листают результаты с учётом фильтра. Кнопка **Закрыть список** очищает список. Чтобы убрать и текущую схему, обновите страницу. Для пакетной конвертации перетащите папку на EXE. Настольная программа обрабатывает только верхний уровень каталога.

### Что означают числа

Сравнение сопоставляет графические объекты предпросмотра по одному, учитывая координаты, цвет, оформление и текст. Два совпадающих проводника считаются дважды. Правка или перенос одного компонента могут изменить несколько объектов. Даже перестановка начала и конца линии может считаться изменением. Листы совмещаются по левому верхнему углу в миллиметрах на бумаге. Разные размеры листов, перестановка графических объектов и отсутствие листа отмечаются отдельно.

Проверка охватывает видимые объекты предпросмотра. По ней нельзя судить об электрической эквивалентности схем, скрытых свойствах или отличиях меньше точности отрисовки. Встроенные картинки могут быть уменьшены или пропущены. Ответственные участки, особенно перекрытия и маски, сверьте с оригиналом. Если B прочитать не удалось, сохраняется предыдущая исправная пара. Перед печатью проверьте оба имени.

<a id="checks"></a>

## v1.6.0 · Checks / Проверки

[Run the tests / Запуск тестов](../verification/README.md#browser) · [Matcher / Алгоритм](../site/diff.js)

| Synthetic change / Контрольное изменение | Removed / Убрано | Added / Добавлено |
| --- | ---: | ---: |
| R1 · 330 → 470 Ω | 1 | 1 |
| SPL7 · 5 → 12 В | 1 | 1 |
| 1 mm wire gap / Разрыв провода 1 мм | 1 | 2 |
| Move a switch and labels / Перенос ключа и надписей | 5 | 5 |
| Duplicate wire at the same location / Совпадающий дубликат проводника | 0 | 1 |
| Wire colour / Цвет линии | 1 | 1 |
| Reorder non-overlapping lines / Перестановка непересекающихся линий | 0 | 0 |
| Fourth sheet added / Новый четвёртый лист | 0 | 26 |
| Bitmap replaced / Замена картинки | 1 | 1 |
| Stacking order only / Только порядок наложения | 0 | 0 |
| Paper size only / Только размер листа | 0 | 0 |
| Wire end shifted 0.1 mm / Сдвиг конца провода на 0,1 мм | 1 | 1 |

The 12 pairs produced 15 sheet comparisons in offline Chromium. Order and paper changes give separate notices. The 0.1 mm case is a regression test, not a minimum detectable change.

В автономном Chromium проверены 12 пар и 15 сопоставлений листов. Изменения порядка и размера бумаги отмечаются отдельными сообщениями. Проверка на 0,1 мм относится к конкретному примеру и не задаёт порог точности.
