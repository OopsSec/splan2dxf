# Choosing an sPlan workflow · Как выбрать инструмент для sPlan

[English](#english) · [Русский](#русский) · [Tests / Тесты](#checks) · [Inputs / Исходные данные](#inputs) · [DXF readers / Проверка DXF](DXF-TOOLS.md#checks)

## English

**For reviewing a drawing**, use ABACOM Viewer as a visual reference, particularly for older formats. **For editing a circuit**, try a schematic editor. **For moving an existing drawing into CAD**, test whether a label can still be edited, a symbol can be moved as a unit and a known distance still measures correctly.

| Tool | What we checked | What this means here |
| --- | --- | --- |
| [ABACOM Viewer][abacom] and [sPlan 8 manual][manual] | The vendor offers viewing and printing from version 4.0. Under Wine 10 we opened the six named tabs of P447A and both [synthetic examples](../examples/). The editor manual covers sheet selection, graphics export and search on pp. 93–100. Its export list includes JPG, PNG, BMP, EMF and SVG. DXF is absent from that list. | Display sheet names and search across sheets. Correct the sample's zoom, scale and circle records. P447A opened on tab 6 in ABACOM and starts on tab 1 here. |
| [Native CAD Viewer][native] | Its README describes SPL7/8, folders, ZIP input, bitmaps and PDF page ranges. The live site recognized our public sample, then failed to create a WebGL context in our browser. Rendering quality and PDF output there remain unverified. | Keep SVG usable with WebGL disabled. Offer page ranges and PDF via the print dialog. v1.5 adds [SPL7 import](SPLAN7.md#english) and a standalone viewer. ZIP input remains unsupported. |
| [PCBX.tools](https://pcbx.tools/formats/splan) | The site describes file upload and one DXF per sheet. We reviewed the documentation only. | Let users select sheets locally and include only the BMP files referenced by those sheets. |
| [OpenLoch][ol] | The editor documents measuring and snapping. We compiled the C++ record reader and writer with Qt 6, without the GUI. A read/write cycle reproduced all 8 public projects, 16 control files and 7 metadata probes byte for byte. In an additional synthetic suite, 18/21 passed. The reader rejected `literal`, `two` and `three`. These are artificial boundary cases. | Add a two-point paper ruler with optional vertex and circle-centre snapping. Support variable-length sheet trailers and document variable lists. |
| [QElectroTech importer][qet] | Rebuilds the circuit on a grid with editable electrical symbols. The [frame fixes](#qelectrotech) keep all five labels in our borderless A4 test. We checked the Python import plan. Rendering in the desktop application remains unverified. | Use QElectroTech to work with connections. Use DXF to preserve drawing coordinates and edit the geometry. |
| [Inkscape][ink] 1.4 | Ran both default DXF outline extensions on our viewer's SVG. The [table below](#checks) counts editable records. The input came from our viewer, so the result does not cover the vendor's SVG exporter. | Keep direct DXF export for editable text and groups. Offer standalone SVG for vector sheets. |
| [Autodesk Viewer][adsk] | Reviewed the documented two-point measurement workflow only. | Show length, ΔX and ΔY. The ruler measures the paper drawing in millimetres. |

[Try three sheets][demo-en]. Search for **470**, fit the drawing, then measure from +5 В to GND. Expect **34.00 mm**. Print `1,3` to keep 330 Ω and 680 Ω only. A blank selection prints the current sheet and `*` selects all. Zoom, search highlights and ruler marks stay out of the file.

The 55-project browser run below includes generated and private samples. A clean DXF audit checks structure. It cannot establish visual fidelity or electrical connectivity. Desktop AutoCAD, the sPlan editor and a physical printer were outside this run. Firefox ESR 153.8 used the first paper size for mixed selections. Print those formats separately and check scale. Large bitmaps can be downsampled in previews and PDFs. Keep the original DXF and BMP files together. See [limits](LIMITS.md) and [other CAD readers](COMPATIBILITY.md).

## Русский

**Для просмотра старых схем** удобен фирменный ABACOM Viewer. **Для изменения электрических связей** подойдёт редактор схем. **Для переноса чертежа в САПР** проверьте три вещи. Можно ли исправить номинал как текст, переместить обозначение вместе с подписями и получить верное расстояние между клеммами?

| Инструмент | Что проверили | Что учли в splan2dxf |
| --- | --- | --- |
| [ABACOM Viewer][abacom] и [руководство sPlan 8][manual] | Производитель предлагает просмотр и печать начиная с версии 4.0. Под Wine 10 открыли P447A с шестью именованными вкладками и оба [наших примера](../examples/). В руководстве редактора на с. 93–100 описаны выбор листов, экспорт и поиск. Среди форматов экспорта указаны JPG, PNG, BMP, EMF и SVG. DXF в этом перечне отсутствует. | Добавили названия листов и сквозной поиск. Исправили масштаб, параметры просмотра и запись окружностей в примерах. P447A у производителя открылся на шестой вкладке, у нас открывается на первой. |
| [Native CAD Viewer][native] | В описании заявлены SPL7/8, открытие папок и ZIP, растровые вставки и диапазоны листов для PDF. Сайт распознал наш публичный пример, затем браузер не смог создать контекст WebGL. Качество отображения и экспорт PDF у этого сервиса оценить не удалось. | Сохранили просмотр через SVG при отключённом WebGL. Добавили выбор страниц и сохранение PDF через печать. В версии 1.5 добавили [импорт SPL7](SPLAN7.md#русский) и автономный просмотрщик. Входные архивы пока не поддерживаются. |
| [PCBX.tools](https://pcbx.tools/formats/splan) | В описании сервиса указаны загрузка файла и отдельный DXF для каждого листа. Изучили только документацию. | Добавили локальный выбор листов. В архив включаем только те BMP, на которые ссылаются выбранные листы. |
| [OpenLoch][ol] | В редакторе описаны измерения и привязки. Собрали модуль чтения и записи C++ с Qt 6 без графического интерфейса. После чтения и записи побайтно совпали 8 публичных проектов, 16 контрольных файлов и 7 примеров с метаданными. Из отдельного набора прошли 18 из 21. Модуль отклонил искусственные граничные случаи `literal`, `two`, `three`. | Добавили линейку с привязкой к вершинам линий и центрам окружностей. Научились читать переменные проекта и окончания листов переменной длины. |
| [Импорт QElectroTech][qet] | Восстанавливает схему на сетке с редактируемыми электрическими обозначениями. После [исправлений обработки рамки](#qelectrotech) в плане импорта листа А4 без рамки остались все пять надписей. Отображение в самой программе пока не проверяли. | Для работы с соединениями попробуйте QElectroTech. Для сохранения координат и редактирования геометрии подойдёт DXF. |
| [Inkscape][ink] 1.4 | Проверили оба расширения экспорта в DXF с настройками по умолчанию. [В таблице ниже](#checks) указано число редактируемых объектов. Взяли SVG из нашего просмотрщика. Результат нельзя переносить на собственный экспорт SVG из редактора sPlan. | Сохранили прямую конвертацию в DXF с текстом и группами. Для векторных листов доступна отдельная выгрузка SVG. |
| [Autodesk Viewer][adsk] | Изучили в документации измерение по двум точкам. | Показываем длину и смещения ΔX и ΔY в миллиметрах на листе. |

[Попробуйте на трёх листах][demo-ru]. Найдите **470**, нажмите «Вписать», затем «Линейка». Между центрами клемм +5 В и GND должно быть **34,00 мм**. Для печати вариантов 330 и 680 Ом укажите `1,3`. Пустое поле означает текущий лист, `*` выбирает все. Увеличение, подсветка и линейка в файл не попадут.

В выборку из 55 проектов вошли и искусственные примеры, и один закрытый проект. Проверка структуры DXF не гарантирует визуального совпадения и правильности электрических связей. Настольный AutoCAD, редактор sPlan и физический принтер в этом прогоне не проверяли. Firefox ESR 153.8 подгонял разные форматы бумаги под первый лист. Печатайте их отдельно и сверяйте масштаб. В просмотре и PDF крупные растровые вставки могут иметь меньшее разрешение. Храните DXF вместе с исходными BMP. Подробнее о [лимитах](LIMITS.md) и [других САПР](COMPATIBILITY.md#русский).

## Checks

### A4 indicator / Блок индикации · 1.7.0

[Source](../examples/indicator.spl8) · [DXF](../examples/indicator.dxf) · [Viewer SVG](../examples/indicator.svg) · [PDF](../examples/indicator.pdf)

| Path / Способ | Model entities / Объекты | TEXT | GROUP |
| --- | ---: | ---: | ---: |
| splan2dxf | 162 | 66 | 11 |
| SVG → Inkscape 1.4 `dxf12_outlines.py` | 8,728 | 0 | 0 |
| SVG → Inkscape 1.4 `dxf_outlines.py` | 7,750 | 0 | 0 |

We ran both extensions with their defaults on the same viewer SVG. Fonts and extension versions affect segment counts. The input is the generated preview, not ABACOM's own SVG export.

Оба расширения запущены с исходными настройками на одном SVG из просмотрщика. Число сегментов зависит от шрифтов и версии расширения. Штатный экспорт SVG из ABACOM в этом опыте не участвовал.

- [QElectroTech reader](https://github.com/qelectrotech/qelectrotech-source-mirror/tree/53014f48c6d0643aa807f856b0c6da5eadcc5363/tools/splan_import) · [Test / Проверка](../verification/qet.py). 156 source records, 189 line vertices, 66 labels, 11 groups. The analyser found eight nets with terminals in the SPL8 and an extra set of unconnected frame lines. Восемь цепей с выводами восстановлены в исходном SPL8. Линии оформления без выводов исключены из подсчёта. В DXF проверяли только графику, надписи и группы.
- [OpenLoch](FORMAT.md#english) · [Примечания к формату](FORMAT.md#русский). Type 12 uses a starting point followed by triples of Bézier controls and endpoints. A seven-point case caught a polyline fallback. На кривой из семи точек выявили ошибку построения, на залитых фигурах проверили флаг отключения контура.
- [Chromium print check](../verification/indicator.py). The one-page PDF has searchable text, vector paths and a 102 mm control distance. Одностраничный PDF проверен по тексту, геометрии рамки и расстоянию между зажимами.

### QElectroTech

On 2 January 2027, QElectroTech merged fixes for [sheet orientation][q-size], [larger sheets][q-large] and [objects near the lower edge of a borderless A4 sheet][q-edge]. In our [retest][q-retest], the import plan kept all five labels instead of one. The circuit at the bottom of the sheet retained both components and both nets. The [merged reader][q-merged] also passed the [A4 comparison](../verification/qet.py) with 156 source objects, 11 DXF groups and eight nets with terminals in the source schematic. The DXF itself carries no netlist.

2 января 2027 года QElectroTech принял исправления [ориентации листа][q-size], [обработки больших форматов][q-large] и [распознавания рамки на А4][q-edge]. При [повторной проверке][q-retest] в плане импорта листа без рамки сохранились пять надписей из пяти. Раньше оставалась одна. У нижнего края листа сохранились оба компонента и обе цепи. В [принятой версии][q-merged] дополнительно сверили 156 объектов исходника, 11 групп DXF и восемь цепей с выводами в исходной схеме. Список электрических соединений в DXF не передаётся.

**Historical sample / Архивная выборка.** Before those fixes, the [older reader][qet] classified 136 of 256 top-level parts and 74 of 135 dots as frame content across 24 sheets with 13 images. This included 37 of 41 parts on the first 841 × 594 mm sheet of Э4. We have not repeated that entire sample on the merged revision.

До исправлений на 24 листах с 13 изображениями [старая версия][qet] отнесла к рамке 136 из 256 компонентов верхнего уровня и 74 из 135 точек. На первом листе Э4 размером 841 × 594 мм в эту группу попали 37 из 41 компонента. Полную выборку на новой версии пока не повторяли.

### Earlier tests / Предыдущие проверки

| Test / Проверка | Result / Результат |
| --- | --- |
| [Metadata probes](../verification/metadata.py) · Обычный лист, описание, X, Y, две переменные, три листа с пустым средним, описание из 301 символа и второй лист | v1.3.0 → v1.4.0 · **1/7 → 7/7** projects, **1/10 → 10/10** sheets |
| [Line ends](FORMAT.md) · Окончания линий | ABACOM Viewer · 12 shapes × 5 sizes × 4 pen widths = 240 combinations. Code 3 now has two open arms. Для кода 3 убраны заливка и основание стрелки. |
| Enlarged chart / Увеличенные образцы | Codes 2, 3, 5 · 60 ends · 100/100 dimensions matched at 20 px/mm after pixel rounding. Длина и полуширина стрелок без обводки, внешний радиус круглого окончания. Оценка по экрану. |
| [WindowText](../internal/converter/text_color_test.go) · Системный цвет текста | 44 labels on 4 P447A sheets → ACI 7. Both system values map to a contrasting colour. Literal BGR `0x00000008` stays unchanged. Явно заданный цвет сохранён. |
| Chromium 149, WebGL disabled · WebGL отключён | 55 projects → 79 DXF, 79 PDF pages, 15 image references · 12,831 model entities, 5,236 TEXT |
| ezdxf audit · Аудит | 79/79 DXF · 0 errors, 0 fixes · 13/13 public BMP payloads identical to v1.3.0 |
| Print · Печать | 100 paper sizes → 100 PDF pages in Chromium · 5,080 mm maximum side / предел стороны |
| [Browser test](../verification/viewer.py) · Проверка интерфейса | RU 1280 px, DE 375 px, EN 320 px · Mouse and touch / Мышь и касания |

Run from the repository root with [test dependencies](../verification/README.md). The commands cover generated cases and UI checks. The complete 55-project sample is not distributed.

Запустите из корня репозитория с [зависимостями для тестов](../verification/README.md). Команды проверяют сгенерированные случаи и интерфейс. Полная выборка из 55 проектов не распространяется.

```sh
go test ./...
go build -trimpath -o ./splan2dxf .
python verification/metadata.py ./splan2dxf
python verification/verify.py ./splan2dxf
python site/build.py
python verification/viewer.py
python verification/indicator.py
python verification/compare_svg.py --svg examples/indicator.svg --dxf examples/indicator.dxf --python /usr/bin/python3
```

## Inputs

- 8 public projects / Публичные проекты · [Lapchik-RTC](https://github.com/Lapchik-RTC/doc) (Э1, Э4, PCB_Remotion_Controller), [Press-P-477A](https://github.com/volodyaredsun/Press-P-477A/tree/main/02-SCHEMES) (P447A), [CallidusRobot](https://github.com/CallidusRobot/Documentation) (Block diagram, Venue), [BLDC drive](https://github.com/fkrenn12/BLDC-Drive-6-sector-commutation/tree/main/sPlan) (Potentiometer-PWM-Modul, Software).
- 16 controlled samples / Контрольные примеры · [spl8-research](https://github.com/alysenko4317/spl8-research).
- 21 [synthetic projects](../verification/fixtures.py), 7 [metadata probes](../verification/metadata.py), 2 [examples](../examples/) and 1 private regression file tested locally / 21 синтетический проект, 7 проверок метаданных, 2 примера и 1 закрытый файл для локальной проверки.

[abacom]: https://www.electronic-software-shop.com/lng/en/support/free-viewer-software/
[manual]: https://www.abacom-online.de/PDF/sPlan80_UK.pdf#page=94
[native]: https://github.com/jfk-solutions/native-cad-viewer
[ol]: https://github.com/denizkoekden/OpenLoch/blob/302b4239e5268c97eb66c2a51151b0284ec4b8af/docs/modules/schematic.md
[q-size]: https://github.com/qelectrotech/qelectrotech-source-mirror/pull/2398
[q-large]: https://github.com/qelectrotech/qelectrotech-source-mirror/pull/2401
[q-edge]: https://github.com/qelectrotech/qelectrotech-source-mirror/pull/2403
[q-retest]: https://github.com/qelectrotech/qelectrotech-source-mirror/pull/2403#issuecomment-8308616273
[q-merged]: https://github.com/qelectrotech/qelectrotech-source-mirror/tree/7f2beae753305305521408807f901cf701dc0670/tools/splan_import
[qet]: https://github.com/qelectrotech/qelectrotech-source-mirror/blob/369d8f2a11b0ab2ac08b92f65d8aa466693b2916/tools/splan_import/README.md
[ink]: https://inkscape.org/
[adsk]: https://help.autodesk.com/cloudhelp/ENU/ADSKVIEWER-Help/files/ADSKVIEWER_Help_AutodeskViewerTools_html.html
[demo-en]: https://oopssec.github.io/splan2dxf/spl8-viewer/#sheets
[demo-ru]: https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#sheets
