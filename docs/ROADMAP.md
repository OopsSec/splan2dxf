# splan2dxf · Roadmap / План развития

[English](#english) · [Русский](#русский) · [Earlier measurements / Архив замеров](#baseline) · [Ideas / Предложения][ideas]

## English

**31 December 2026 · Stabilization.** Tasks 13–15 are fixed in the current source. Use the website or its [standalone viewer][webviewer] for the comparison fix. Windows 1.13.2 predates it. CAD and device checks remain open.

| Available now | Verified | Still open |
| --- | --- | --- |
| Website and [standalone HTML][webviewer] at [24c367c][reviewed] | [Site checks][pages-run] cover 24 pages in three languages and Chromium downloads, printing and examples. [Firefox and WebKit][browser-run] passed Cyrillic search and the two-sheet download in order 3, 1 at 320 px | Test the new controls on physical phones |
| [Windows 1.13.2][win] and [Scoop][scoop-run] | Matching ZIP checksum, installation, shortcut and five DXF sheets | The bundled viewer predates the separate DXF copy without frame objects and the binding margin. Use the site or its standalone HTML for both |
| [A4 sample][trial-en] | 162 model entities, 66 labels, 11 groups. Terminal spacing is 102 mm in DXF and 102.042 mm in the [reference PDF](../examples/indicator.pdf) | KOMPAS import and physical print. The [AutoCAD report](AUTOCAD.md#english) covers an earlier A4 revision |

### 1. Fixes and regression checks

- [x] **13 · Comparison warnings.** The [comparison test](../verification/compare.py) uses unsupported line ends that leave identical previews. It checks A, B and both files on screen and in the PDF, then replaces them with a clean pair.
- [x] **14 · FreeCAD literal text.** The [experimental importer](../verification/README.md#fcstd) preserves `x^2`, `100%%`, spaces, Cyrillic and single percent signs. Reopened the FCStd in FreeCAD 1.0.0 on Debian 13. The A4 check covers 66 labels and their angles, four junctions and six arrowheads. Other versions remain untested.
- [x] **15 · KOMPAS section links.** [Sharing](../verification/sharing.py) and language changes keep `#steps` and `#formats` in English, Russian and German. Opening A4 from `#trial` keeps the guide section and gives the drawing its own `#a4` link. Unknown fragments and query strings are excluded.

### 2. Verify in CAD and on devices

Start with [one public A4 sheet][trial-en]. Report FRW and CDW separately in [issue #36][kompas]. Include the KOMPAS version, import settings, centre distance and differences from the PDF. A short comment is enough. Keep personal files private. Each untested path remains unconfirmed.

- [ ] **16 · FRW fragment.** Import the full DXF in millimetres at scale 1. Save and reopen in KOMPAS. Check the 102 mm spacing, Cyrillic, the 180° document number at the top, junctions and arrows. Try editing the R1 value of 330.
- [ ] **17 · CDW drawing.** Insert the separate copy into a 1:1 view. Expect 63 of 162 DXF model entities including 16 labels. The 99 omitted `SP_FRAME` entities include the title block and parts list. Check for one destination frame and download the full DXF again to confirm it is intact. Hidden fields may remain in the copy.
- [ ] **18 · Desktop CAD.** Repeat the measurement on the [revised A4](AUTOCAD.md#english). In the separate [34 mm example][demo-en], select R1 with a mouse, move it 5 mm and record how the fill, labels and wire behave. Include group selection settings in [#7][mouse].
- [ ] **10 · Phone and paper.** In the [lab][lab-en], measure 102 mm and find “Светодиод красный” in the PDF [on a phone][phone]. Check the round trip from the parts list to R1 in [Safari on a device][safari]. For a [paper test][paper], include printer model, stock, scale and margins. Aim for 102 mm at 1:1. With A4 and 5 mm margins expect 97.14 mm without extra binding or 89.86 mm with 15 mm extra on the left.

### 3. Before the next release

- [ ] **19 · Check the actual package.** Run the [Windows and Linux checks][native-run] and open the extracted viewer offline. Repeat the comparison in task 13 and the print checks in task 10, compare both DXFs in task 17 and verify XLSX and sheet order 3, 1. Run the separate [comparison, printing, sharing, folder and layout tests](../verification/README.md#browser). Review menu names on [German Windows][de]. List remaining CAD and device limitations in the release notes.
- [ ] **12 · Build provenance.** Evaluate [artifact attestations][attest] separately. Check a downloaded ZIP with `gh attestation verify`. Report the checksum, build provenance and [EXE signing status](SIGNING.md#english) separately.

**After stabilization.** Test reserved sheets and saved variables in sPlan 8 with public examples, then ambiguous [SPL7 encodings](SPLAN7.md#english). Keep the relay example, portable PDF links and Windows view-only mode in the [earlier backlog][prior] until there is a reproducible use case. Before testing electrical transfer to KiCad or QElectroTech, obtain a fixture with known pins, crossings without junctions and a reference netlist. DXF currently transfers graphics and text. Native CDW/FRW output, KOMPAS-Electric projects and PCB routing are outside the current plan.

**Feedback.** Reproduce suggestions, thank contributors and identify the tested version. Keep search checks to one brief monthly review. Prioritize problems that users can demonstrate with a public example.

## Русский

**31 декабря 2026 · Стабилизация.** Задачи 13–15 закрыты в исходном коде. Исправление сравнения доступно на сайте и в [автономном HTML][webviewer]. Архив Windows 1.13.2 вышел раньше. Остаются проверки в САПР и на устройствах.

| Что доступно | Что проверено | Что ещё нужно |
| --- | --- | --- |
| [HTML для работы без сети][webviewer] и сайт на [24c367c][reviewed] | [Проверки сайта][pages-run] охватили 24 страницы на трёх языках, выгрузку и печать в Chromium. [Firefox и WebKit][browser-run] при ширине 320 пикселей прошли тесты поиска по кириллице и выгрузки листов 3 и 1 в заданном порядке | Проверить новые кнопки на телефонах |
| [Windows 1.13.2][win] и [Scoop][scoop-run] | Совпала контрольная сумма ZIP. Проверены установка, ярлык и пять листов DXF | В просмотрщике из архива ещё нет копии без рамки и дополнительного поля слева. Они есть на сайте и в HTML с сайта |
| [Пример А4][trial-ru] | 162 объекта, 66 надписей, 11 групп. Между центрами XT1 и XT2 в DXF 102 мм, в [эталонном PDF](../examples/indicator.pdf) 102,042 мм | Проверить импорт в КОМПАС и распечатку на бумаге. [Отчёт AutoCAD](AUTOCAD.md#русский) относится к прежней редакции А4 |

### 1. Исправления и проверки

- [x] **13 · Предупреждения при сравнении.** В [тесте](../verification/compare.py) неизвестные окончания линий дают одинаковые изображения. Проверяем предупреждения для A, B и обоих файлов на экране и в PDF. После замены на два одинаковых файла без предупреждений они снова отмечаются как совпадающие.
- [x] **14 · Спецсимволы в FreeCAD.** После [импорта](../verification/README.md#fcstd) и повторного открытия FCStd в FreeCAD 1.0.0 на Debian 13 сохранились `x^2`, `100%%`, пробелы, кириллица и одиночный процент. На А4 проверены 66 надписей и их углы, четыре узла и шесть наконечников. Другие версии ещё не проверяли.
- [x] **15 · Ссылки на разделы КОМПАС.** [«Поделиться»](../verification/sharing.py) и смена языка сохраняют `#steps` и `#formats` на русском, английском и немецком. При открытии А4 из `#trial` ссылка на раздел сохраняется. У самого примера остаётся `#a4`. Неизвестные фрагменты и параметры запроса отбрасываются.

### 2. Что проверить на реальных схемах и устройствах

Начать с [одного учебного листа][trial-ru]. Результаты FRW и CDW записывать отдельно в [задачу № 36][kompas]. Нужны версия КОМПАС, режим чтения, размер по центрам и отличия от PDF. Достаточно короткого комментария без рабочих файлов. Успешная проверка FRW оставляет вопрос о CDW открытым, и наоборот.

- [ ] **16 · Фрагмент FRW.** Прочитать полный DXF в миллиметрах с коэффициентом 1. Сохранить в КОМПАС и открыть заново. Измерить 102 мм, сверить кириллицу, поворот верхнего обозначения на 180°, точки и стрелки. Попробовать отредактировать «330» у R1.
- [ ] **17 · Чертёж CDW.** Вставить в текущий вид 1:1 копию без рамки. На А4 из 162 объектов должны остаться 63, включая 16 надписей. В число 99 исключённых объектов слоя `SP_FRAME` входят штамп и перечень. Проверить, что своя рамка чертежа одна, а повторная загрузка полного DXF возвращает весь лист. Скрытые поля могут оставаться в копии.
- [ ] **18 · Настольная САПР.** Повторить измерение на [обновлённом А4](AUTOCAD.md#русский). На отдельном [примере 34 мм][demo-ru] выбрать R1 мышью, сдвинуть на 5 мм и отметить, что произошло с заливкой, надписями и проводом. Указать режим выбора групп в [№ 7][mouse].
- [ ] **10 · Телефон и бумага.** На [практикуме][lab-ru] измерить 102 мм и найти «Светодиод красный» в сохранённом PDF [с телефона][phone]. В [Safari на устройстве][safari] отдельно проверить переход из перечня к R1 и обратно. Для [бумажного замера][paper] указать модель принтера, бумагу, масштаб и поля. При печати 1:1 цель 102 мм. При подгонке А4 с полями 5 мм ожидается 97,14 мм без дополнительной подшивки или 89,86 мм с отступом 15 мм.

### 3. Перед следующим выпуском

- [ ] **19 · Проверить сам архив.** Прогнать [проверки Windows и Linux][native-run] и открыть HTML из только что распакованного ZIP без сети. Повторить проверки из пунктов 13 и 10, сравнить обычный DXF и копию из пункта 17, проверить XLSX и порядок листов 3, 1. Запустить отдельные [тесты сравнения, печати, ссылок, папок и компоновки](../verification/README.md#browser). Сверить названия команд на [немецкой Windows][de]. В описании выпуска перечислить ограничения по САПР и устройствам.
- [ ] **12 · Происхождение сборки.** Отдельно оценить [аттестацию архива][attest] и проверить скачанный ZIP через `gh attestation verify`. Контрольная сумма, подтверждение происхождения и [цифровая подпись EXE](SIGNING.md#русский) отвечают на разные вопросы.

**После стабилизации.** Вначале проверить резервные листы и переменные sPlan 8 на открытых примерах, затем спорные кодировки [SPL7](SPLAN7.md#русский). Связи катушки и контактов, переходы внутри PDF и просмотр из Проводника остаются в [списке идей][prior] до появления проверяемых примеров. Для переноса электрических связей в KiCad или QElectroTech нужен тестовый проект с известными выводами, пересечениями без соединения и эталонным списком цепей. До этого DXF передаёт графику и текст. Прямую запись CDW и FRW, проект КОМПАС-Электрик и разводку платы не обещаем.

**Обратная связь.** Проверять воспроизводимость предложений, благодарить авторов и указывать версию, в которой подтверждён результат. Для поиска достаточно одной короткой проверки в месяц. Приоритет у реальных затруднений, которые можно показать на открытом примере.

## Completed / Выполнено

The original task numbers are retained. Items 10 and 12 remain open above.

Сохранена нумерация первого плана. Задачи 10 и 12 остаются открытыми.

| № | Result / Результат | Evidence / Проверка |
| --- | --- | --- |
| 01 | Ordered DXF and Excel downloads / Порядок выгрузки DXF и Excel | [3, 1](../verification/xlsx.py) |
| 02 | Five DXF references / Пять эталонных листов | [Regression](../verification/README.md#dxf-regression) |
| 03 | Go 1.27.5 | [Windows, Linux][native03] · [Web][web03] |
| 04 | Two samples in the checker / Два примера в проверке DXF | [34 mm][demo-en] · [102 mm][indicator-en] · [34 мм][demo-ru] · [102 мм][indicator-ru] |
| 05–07 | Filter by reason, locate a part, distinguish repeats / Фильтр по причине, переход к детали и различение повторов | [R1][example-en] · [Пример][example-ru] |
| 08 | Open the list before building a drawing / Открытие перечня до построения чертежа | [1, 10, 100](../verification/listing.py) |
| 09 | Independent AutoCAD 2024 Core Console report / Независимый отчёт magixx259 | [#2][cad] · [AutoCAD](AUTOCAD.md) |
| 11 | Scheduled Firefox and WebKit checks / Регулярная проверка Firefox и WebKit | [Tests](../verification/cross_browser.py) · [Run][browser-run] |

## Baseline

**Historical measurements / Архив замеров**

[Source revision / Исходный код][snapshot] · 2026-12-30 · [Public samples / Открытые примеры](COMPARISON.md#inputs)

### Components / Компоненты

Eight SPL8 projects, 24 sheets. Five files contained component records. The second worksheet lists one primary reason for each of the 283 rows needing review. A row can have other problems too.

Из восьми проектов с 24 листами в пяти были записи компонентов. Для каждой из 283 спорных записей указана одна основная причина. В одной строке могут быть и другие проблемы.

| Result / Результат | Records / Записей |
| --- | ---: |
| Counted / Учтено | 54 |
| Hidden fields / Скрытые поля | 68 |
| Check reference / Уточнить обозначение | 64 |
| Duplicate reference / Повтор обозначения | 57 |
| Missing reference / Нет обозначения | 49 |
| Missing value / Нет значения | 45 |
| **Total / Всего** | **337** |

All 58 numeric-only references in the group of 64 came from one project. Of those, 49 also lacked a value. Check any proposed grouping rule on independently labelled projects. Track incorrect merges and time spent checking a drawing.

Все 58 цифровых обозначений из группы 64 встретились в одном проекте. У 49 из них отсутствует и значение. Новые правила группировки проверяем на других, независимо размеченных схемах. Важны ошибочные объединения и время, затраченное на сверку.

### Excel preview / Открытие перечня

These timings predate task 08. The [current fixture](../verification/listing.py) has a different number of rows per sheet and opens the table first. Compare speeds only with the same input and hardware.

Эти замеры сделаны до задачи 08. В [текущем тесте](../verification/listing.py) другое число строк на лист, а перечень открывается первым. Для сравнения скорости нужны одинаковые данные и оборудование.

| Sheets / Листы | Rows / Строки | DXF or ZIP ready / Готов DXF или ZIP, ms | Table visible / Таблица открыта, ms |
| ---: | ---: | ---: | ---: |
| 1 | 3 | 420 | 1181 |
| 10 | 30 | 817 | 1271 |
| 100 | 300 | 2205 | 3545 |

Medians from file selection, in milliseconds. One warm-up, three runs per size in rotating order. Repeated the first sheet of [variants.spl8](../examples/variants.spl8). Chromium 159 on localhost, 390 × 780 emulation on a shared host. The visibility marker was removal of `hidden` from `#count-view`. In all nine runs the first worker returned a DXF or ZIP before a second worker prepared the list. Measure again on the same machine before and after changing this path.

В обеих колонках отсчёт идёт от выбора файла. Приведена медиана трёх прогонов после прогрева. Повторяли первый лист примера, меняя порядок запусков. Во всех девяти опытах до перечня создавался DXF или ZIP. Контрольная точка — снятие атрибута `hidden` у `#count-view`. Chromium 159, 390 × 780, локальный сервер на общей машине. Для 100 листов разброс 2,54–4,50 с. Скорость на телефоне проверяется отдельно.

### Builds / Сборки

| Go | converter.wasm, bytes / байт | SPlanViewer.html, bytes / байт | ZIP Windows x64, bytes / байт |
| --- | ---: | ---: | ---: |
| 1.25.5 | 4,917,318 | 6,843,792 | 3,260,918 |
| 1.26.12 | 5,033,879 | 6,999,208 | 3,364,991 |
| 1.27.5 | 6,417,497 | 8,844,032 | 3,887,479 |

Local Linux builds using [the packaging script](../scripts/package.py). Checked both worksheet values, 13 BMPs and 24 DXFs from the Linux CLI. Compare DXF bytes after normalizing only the values of `$TDCREATE`, `$TDUCREATE`, `$TDUPDATE`, `$TDUUPDATE`, `$FINGERPRINTGUID` and `$VERSIONGUID` in HEADER. All matched.

Собрали три версии в Linux. У консольных сборок совпали значения обеих вкладок XLSX, 13 BMP и 24 DXF после исключения значений только шести указанных полей заголовка. При смене компилятора сравниваем содержимое архивов, при повторной сборке теми же инструментами дополнительно сверяем сам дистрибутив.

[Go update][pr03]. Rebuilding the same source with Go 1.27.5 increased the WebAssembly file by 30.5%, the offline viewer by 29.2% and the ZIP by 19.2% over 1.25.5. The EXE grew from 3,138,048 to 3,276,288 bytes (+4.4%). The Linux build with 1.25.5 reproduced the [v1.11.0 ZIP][release]. With 1.27.5, the [native Windows job][native03] produced the same ZIP digest as Linux. It ran the extracted EXE and tested both viewer downloads in Chromium.

[Обновление Go][pr03]. На тех же исходниках с Go 1.27.5 размер WebAssembly вырос на 30,5%, автономного просмотрщика — на 29,2%, архива — на 19,2%. EXE вырос с 3 138 048 до 3 276 288 байт (+4,4%). На 1.25.5 в Linux воспроизвели [архив 1.11.0][release]. На 1.27.5 контрольные суммы ZIP из Linux и [Windows][native03] совпали. В Windows запустили распакованный EXE и проверили выгрузку XLSX и DXF в Chromium.

### Working agreement / Как работать по плану

One small change per review. Start with a failing example, make it pass, then run an unrelated control. Compare the same measurement before and after. For changes made with an assistant, repeat the check independently using the public sample. A second reader should verify output from the converter. Tick the item in both languages and link the evidence. If a test is intermittent, keep the first failure and investigate it.

Одно изменение за один шаг. Сначала воспроизвести проблему на примере, затем исправить её и проверить соседнюю функцию. Для изменений с помощью ИИ повторить проверку на открытом примере. Результат конвертации прочитать другой программой. Отмечать выполненную задачу на двух языках со ссылкой на результат. Если повторный запуск прошёл, сохранить сведения о первом сбое и выяснить причину.

- [Go support policy](https://go.dev/doc/devel/release) · [Go 1.27, JSON and compression](https://go.dev/doc/go1.27) · [WebAssembly runtime](https://go.dev/wiki/WebAssembly)
- [KiCad 10, symbol fields](https://docs.kicad.org/10.0/en/eeschema/eeschema.html) · [sPlan 8 manual](https://www.abacom-online.de/PDF/sPlan80_UK.pdf#page=66) · [QElectroTech PDF links](https://qelectrotech.org/bugtracker/view.php?id=260) · [PDF portability](https://qelectrotech.org/forum/viewtopic.php?id=3175)
- [Small changes](https://dora.dev/capabilities/working-in-small-batches/) · [Search reports](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights) · [Playwright browsers](https://playwright.dev/python/docs/browsers) · [Contributing](../.github/CONTRIBUTING.md)

[demo-en]: https://oopssec.github.io/splan2dxf/splan-to-dxf/#demo
[indicator-en]: https://oopssec.github.io/splan2dxf/splan-to-dxf/#indicator
[demo-ru]: https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#demo
[indicator-ru]: https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#indicator
[pr03]: https://github.com/OopsSec/splan2dxf/pull/5
[native03]: https://github.com/OopsSec/splan2dxf/actions/runs/52686910891
[web03]: https://github.com/OopsSec/splan2dxf/actions/runs/52686910860
[release]: https://github.com/OopsSec/splan2dxf/releases/tag/v1.11.0
[snapshot]: https://github.com/OopsSec/splan2dxf/tree/4a102fdb599ec240024d417eb96e55f73555a83d
[example-en]: https://oopssec.github.io/splan2dxf/splan-to-excel/#sheets
[example-ru]: https://oopssec.github.io/splan2dxf/ru/splan-v-excel/#sheets
[mouse]: https://github.com/OopsSec/splan2dxf/issues/7
[cad]: https://github.com/OopsSec/splan2dxf/issues/2
[de]: https://github.com/OopsSec/splan2dxf/issues/3
[ideas]: https://github.com/OopsSec/splan2dxf/discussions/categories/ideas
[attest]: https://docs.github.com/en/actions/concepts/security/artifact-attestations

[reviewed]: https://github.com/OopsSec/splan2dxf/tree/24c367ce681462f7db53f06825461ccd58187f99
[webviewer]: https://oopssec.github.io/splan2dxf/SPlanViewer.html
[win]: https://github.com/OopsSec/splan2dxf/releases/tag/v1.13.2
[native-run]: https://github.com/OopsSec/splan2dxf/actions/runs/52846452018
[pages-run]: https://github.com/OopsSec/splan2dxf/actions/runs/52846452032
[browser-run]: https://github.com/OopsSec/splan2dxf/actions/runs/52848600297
[scoop-run]: https://github.com/OopsSec/splan2dxf/actions/runs/52839016674
[trial-en]: https://oopssec.github.io/splan2dxf/splan-to-kompas/#trial
[trial-ru]: https://oopssec.github.io/splan2dxf/ru/splan-v-kompas/#trial
[lab-en]: https://oopssec.github.io/splan2dxf/splan-lab/
[lab-ru]: https://oopssec.github.io/splan2dxf/ru/praktikum-splan/
[kompas]: https://github.com/OopsSec/splan2dxf/issues/36
[phone]: https://github.com/OopsSec/splan2dxf/issues/17
[safari]: https://github.com/OopsSec/splan2dxf/issues/13
[paper]: https://github.com/OopsSec/splan2dxf/discussions/20
[prior]: https://github.com/OopsSec/splan2dxf/blob/24c367ce681462f7db53f06825461ccd58187f99/docs/ROADMAP.md
