# splan2dxf · Roadmap / План развития

[English](#english) · [Русский](#русский) · [Tests / Замеры](#baseline) · [Ideas / Предложения][ideas]

## English

**Spend less time finding a component.** Start with [the three-sheet example][example-en]. Find R1, check the value against its symbol and export only the sheets you need. Click R1 on sheet 2 to check the 470 Ω resistor.

This plan starts from [v1.11.0][release] on 30 December 2026. Priorities can change as reports come in. There are no promised dates. A useful report includes the task number, a public example, expected result, actual result and app version.

**Try task 10 on a phone.** Try [selecting R1 with the mouse in desktop CAD][mouse]. We also welcome [physical print measurements][report].

[German guide review #3][de] is also open.

### First changes

- [x] **01 · Check both downloads.** [Chromium checks](../verification/README.md#browser) now run before publishing the site and Windows ZIP. With sheets 3 and 1 selected, R1 shows 680 Ω then 330 Ω. The XLSX keeps all six rows. Both DXFs are checked in order, including their labels.
- [x] **02 · Compare DXF output across builds.** The [regression test](../verification/README.md#dxf-regression) checks four sheets against v1.11.0, the revised A4 example against v1.13.2 and both drawings in the browser ZIP. Only the [six generated header values](#baseline) can differ. Controls change the DXF version, replace a label, move a line endpoint and remove a group.
- [x] **03 · Update both builds.** [Windows and Linux][native03] and [the web and offline viewers][web03] passed checks 01–02 with [Go 1.27.5](../.github/go-version). The minimum in `go.mod` remains 1.23. See [build sizes](#baseline).
- [x] **04 · Choose a drawing in the DXF checker.** Open [demo.dxf (34 mm)][demo-en] or [indicator.dxf (A4, 102 mm)][indicator-en]. The [lab](PRACTICE.md#english) opens the A4 drawing directly. [Online](../verification/dxf_ui.py) and [offline](../verification/offline_check.py) tests check counts and downloads in English, Russian and German. Measure distances separately in CAD.

### Parts list

- [x] **05 · Filter by review reason.** The first warning determines the count. All warnings stay visible on the row. [Browser tests](../verification/xlsx.py) check that a row with three warnings counts once and that XLSX and CSV include all records on the selected sheets.
- [x] **06 · Open the exact part.** Click an underlined reference to locate one visible component on its sheet. The viewer skips R10, R11 and unrelated labels reading R1. It keeps the export selection and restores the filter, scroll position and focus when you return. Text search still accepts partial matches.
- [x] **07 · Handle ambiguity.** In the web viewer, groups offer individual links. Repeats use the original field position on the correct sheet, even inside nested components. Hidden or split labels offer no direct link. The highlight stays out of the exported drawing.
- [x] **08 · Open the list without creating a drawing first.** The Excel page reads sheet names and builds the workbook in one pass. The first request to see a drawing builds the DXF and previews. The [browser check](../verification/listing.py) covers 1, 10 and 100 sheets, cancellation, replacement, code pages, empty lists and limits.

### Independent checks

- [x] **09 · Collect one reproducible CAD result.** [Issue #2][cad] now has a [report from magixx259](AUTOCAD.md#english) for `demo.dxf` in AutoCAD 2024 Core Console on Windows 11. The terminals measured 34 mm apart. The report covers PDF labels, a text edit, group movement and reopening the DWG. [Compatibility notes](COMPATIBILITY.md#english) list the scope.
- [ ] **10 · Test the lab on a real phone.** The [three-minute exercise](https://oopssec.github.io/splan2dxf/splan-lab/) has a share link, classroom QR code and [browser checks](../verification/lab.py). We still need [one first-time user report](https://github.com/OopsSec/splan2dxf/issues/17) covering the 102 mm reading and Cyrillic text in an exported PDF.
- [x] **11 · Check other browsers.** The [weekly run](../.github/workflows/browsers.yml) covers A4, Cyrillic search and the DXF archive for sheets 3 and 1 at 320 px in Firefox and WebKit. [Run locally](../verification/README.md#firefox-and-webkit) or [check Safari on a device](https://github.com/OopsSec/splan2dxf/issues/13). Physical print measurements are separate.
- [ ] **12 · Verify the origin of the Windows archive.** Pilot [GitHub artifact attestations][attest] on a trusted build. Verify the downloaded ZIP against this repository with `gh attestation verify`. Keep the checksum and [Windows signature status](SIGNING.md#english) distinct.

### Feedback and search

- **After a release**, note the ZIP download count after our own checks. Track subsequent downloads separately from verified CAD reports. A download can be a repeat or a bot.
- **Weekly**, check [GitHub Traffic][traffic] and recurring questions. Keep dated snapshots of the 14-day window. Never sum overlapping windows.
- **Every 28 days**, compare the four tasks of opening a file, exporting DXF, printing and checking parts in [Search Console][search]. Use two complete, non-overlapping windows once data is available. Pick one page with impressions and few clicks. Test one clearer example on it. Keep drawings, search terms entered in the viewer and file names local.

**Further experiments.** Test reserved sheets and saved variable expansions against [ABACOM’s November 2026 update][abacom]. Ask for a small, shareable relay example before linking coils and contacts. Test internal PDF navigation after renaming the PDF and moving it to another folder. Consider a Windows view-only action if people request it. It must leave the source and adjacent files untouched. Electrical connectivity, automatic purchasing and legacy `.spl` import need separate evidence.

## Русский

**Ближайшая цель — сократить ручную сверку схемы.** Откройте [пример на трёх листах][example-ru] и найдите R1. Нажмите обозначение на втором листе, чтобы увидеть резистор 470 Ом.

Рабочий план на 30 декабря 2026 года для [версии 1.11.0][release]. Порядок можно менять по результатам проверок. Даты выпусков пока не назначены. Для предложения достаточно номера задачи, открытого примера, ожидаемого и фактического результата, названия и версии программы.

**С чего начать.** Задачу 10 можно проверить с телефона. В настольной САПР можно [проверить выбор R1 мышью][mouse]. Также нужны [результаты измерений на бумаге][report].

Для проверки немецкой инструкции открыта [задача № 3][de].

### Ближайшие изменения

- [x] **01 · Проверять обе выгрузки до публикации.** [Тест в Chromium](../verification/README.md#browser) запускается для сайта и просмотрщика из архива Windows. На листах 3 и 1 поиск R1 показывает 680 и 330 Ом. В XLSX остаются все шесть записей. Проверяются порядок и надписи в обоих DXF.
- [x] **02 · Выявлять изменения DXF при обновлении сборки.** [Тест](../verification/README.md#dxf-regression) сверяет четыре листа с версией 1.11.0, обновлённый А4 с версией 1.13.2 и проверяет оба чертежа из браузерного ZIP. Допустимы различия только в [шести полях заголовка](#baseline). Контрольные примеры меняют версию DXF и надпись, сдвигают конец линии и удаляют группу.
- [x] **03 · Обновить Go в обеих сборках.** [Программы для Windows и Linux][native03], [сайт и автономный просмотрщик][web03] прошли проверки 01–02 на [Go 1.27.5](../.github/go-version). В `go.mod` оставили минимум 1.23. [Размеры сборок](#baseline).
- [x] **04 · Выбирать образец в проверке DXF.** Доступны [demo.dxf (34 мм)][demo-ru] и [indicator.dxf (А4, 102 мм)][indicator-ru]. Из [практикума](PRACTICE.md#русский) сразу открывается лист А4. На трёх языках проверяются счётчики и скачивание [на сайте](../verification/dxf_ui.py) и [без интернета](../verification/offline_check.py). Расстояния нужно измерять в САПР.

### Перечень элементов

- [x] **05 · Отбирать записи по причине проверки.** Фильтр учитывает строку по первой причине. В самой строке видны все замечания. [Тест в браузере](../verification/xlsx.py) проверяет, что строка с тремя замечаниями учтена один раз, а в XLSX и CSV остались все записи выбранных листов.
- [x] **06 · Переходить к конкретной детали.** Подчёркнутое обозначение открывает деталь на её листе. Для R1 пропускаются R10, R11 и посторонние надписи R1. Выбор листов сохраняется. При возврате восстанавливаются фильтр, прокрутка и фокус. Обычный поиск работает по части надписи.
- [x] **07 · Уточнять неоднозначные совпадения.** В веб-просмотрщике можно выбрать деталь внутри группы. Повторы различаются по листу и позиции исходного поля даже у вложенных элементов. Скрытые и разбитые надписи не получают прямых ссылок. Подсветка не попадает в выгрузку.
- [x] **08 · Открывать перечень без предварительной сборки DXF.** Страница Excel читает имена листов и готовит книгу за один проход. DXF и изображения создаются при первом переходе к схеме. [Тест в браузере](../verification/listing.py) проверяет 1, 10 и 100 листов, отмену, замену файла, смену кодировки, пустой перечень и ограничения.

### Независимые проверки

- [x] **09 · Получить воспроизводимый результат из САПР.** В [задаче № 2][cad] получен [отчёт magixx259](AUTOCAD.md#русский) о проверке `demo.dxf` в AutoCAD 2024 Core Console под Windows 11. Между клеммами получилось 34 мм. В отчёте описаны надписи в PDF, правка номинала, перемещение группы и повторное открытие DWG. [Границы проверки](COMPATIBILITY.md#русский) указаны в документации.
- [ ] **10 · Проверить практикум на телефоне.** У [практикума](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/) есть ссылка, QR-код для группы и [автотест](../verification/lab.py). Ждём [отзыва нового пользователя](https://github.com/OopsSec/splan2dxf/issues/17) о замере 102 мм и поиске русской надписи в сохранённом PDF.
- [x] **11 · Проверять другие браузеры.** [По понедельникам](../.github/workflows/browsers.yml) в Firefox и WebKit проверяем лист А4, поиск по кириллице и архив с DXF листов 3 и 1 при ширине окна 320 пикселей. [Запуск вручную](../verification/README.md#firefox-and-webkit). Отдельно ждём проверки [в Safari на устройстве](https://github.com/OopsSec/splan2dxf/issues/13) и замеров на бумаге.
- [ ] **12 · Подтвердить происхождение архива Windows.** Попробовать [аттестацию сборки на GitHub][attest]. Проверить скачанный ZIP через `gh attestation verify` с указанием репозитория. Отдельно указывать контрольную сумму и [статус цифровой подписи EXE](SIGNING.md#русский).

### Обратная связь и поиск

- **После выпуска** записать число загрузок ZIP после наших проверок. Дальнейшие скачивания и подтверждённые отзывы из САПР считать отдельно. Один человек или робот может скачать архив несколько раз.
- **Раз в неделю** просмотреть [GitHub Traffic][traffic] и повторяющиеся вопросы. Сохранять дату каждого среза за 14 дней. Не суммировать пересекающиеся периоды.
- **Раз в 28 дней** смотреть в [Search Console][search] страницы просмотра, DXF, печати и перечня. Когда накопятся данные, сравнить два полных непересекающихся периода. Выбрать одну страницу с показами и редкими переходами. Проверить, помог ли более понятный пример. Чертежи, имена файлов и поисковые строки из просмотрщика остаются на устройстве.

**Перед расширением поддержки форматов.** Сверить резервные листы и сохранённые значения переменных с [ноябрьским обновлением ABACOM][abacom]. Для связи катушки и контактов получить небольшой открытый пример реле. Переходы в PDF проверять после переименования файла и переноса в другую папку. При подтверждённом спросе попробовать отдельное открытие из Проводника без изменения исходника и создания файлов рядом. Для восстановления электрических связей, заказа деталей и старого `.spl` пока мало проверочных данных.

## Baseline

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
[traffic]: https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository
[search]: ../site/README.md#google-search-console
[release]: https://github.com/OopsSec/splan2dxf/releases/tag/v1.11.0
[snapshot]: https://github.com/OopsSec/splan2dxf/tree/4a102fdb599ec240024d417eb96e55f73555a83d
[example-en]: https://oopssec.github.io/splan2dxf/splan-to-excel/#sheets
[example-ru]: https://oopssec.github.io/splan2dxf/ru/splan-v-excel/#sheets
[report]: https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml
[mouse]: https://github.com/OopsSec/splan2dxf/issues/7
[cad]: https://github.com/OopsSec/splan2dxf/issues/2
[de]: https://github.com/OopsSec/splan2dxf/issues/3
[ideas]: https://github.com/OopsSec/splan2dxf/discussions/categories/ideas
[abacom]: https://www.electronic-software-shop.com/lng/en/support/service-updates-for-current-versions/service-update-for-splan-80.html
[attest]: https://docs.github.com/en/actions/concepts/security/artifact-attestations
