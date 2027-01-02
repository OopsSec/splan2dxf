# splan2dxf help · Помощь по splan2dxf

[English](#english) · [Русский](#русский)

## English

[Download for Windows x64](https://github.com/OopsSec/splan2dxf/releases/latest) · [Quick start](README.md#quick-start) · [Search issues](https://github.com/OopsSec/splan2dxf/issues?q=is%3Aissue)

[Try the browser converter](https://oopssec.github.io/splan2dxf/) for one .spl8 or .spl7 file up to 16 MiB and 100 sheets. Download the result and extract the entire ZIP if one is generated. For a browser problem, include the browser name and version.

Extract `SPlan8ToDXF_Win64.zip` and drop a `.spl8` or `.spl7` drawing onto `SPlan8ToDXF.exe`. Conversion runs locally. No installation or Python is needed.

| What happened? | What to check |
| --- | --- |
| An old bookmark or QR code no longer works | Save the [current viewer](https://oopssec.github.io/splan2dxf/spl8-viewer/) and reprint the [worksheet with its new QR code](https://oopssec.github.io/splan2dxf/splan-lab/#worksheet). ZIPs through 1.13.0 contain earlier links. Use the [current guide](docs/START_HERE.txt) or [update your Scoop source](docs/SCOOP.md#existing-bucket). |
| No DXF appeared | Check the folder containing the drawing. Repeated exports add `(2)`, `(3)` and so on. Multiple sheets get `_001`, `_002` and so on. With `--zip`, look for a ZIP instead. |
| Garbled sPlan 7 text | Change the encoding above the drawing to 1251 for Cyrillic or 1252 for Western text. Check [known limits](docs/SPLAN7.md#english). |
| The file was rejected | Try `.spl7` directly (beta). For `.spl` and unsupported layouts save a copy in sPlan 8. Renaming the extension does not convert the file. For a failed `.spl8`, keep the error message and sheet number. |
| Cannot save | Copy the drawing into an empty folder you can write to, then convert the copy. |
| Images are missing | Keep the generated `SP_*.bmp` files beside the DXF. Extract the whole project ZIP before opening a sheet. |
| I can see Ключ but cannot find it | Copy the label from the text editor in CAD into the search box. If that works, check the first letter. Cyrillic К (U+041A) looks like Latin K (U+004B). Check the source before replacing any identifiers. |
| The drawing looks different | Measure a known distance in model space in millimetres. Compare text, arrowheads and masks with the original. Check print preview at 1:1 with automatic fitting off. |

[More checks before printing](docs/COMPATIBILITY.md#english) · [File limits](docs/LIMITS.md#english)

### Get help or give feedback

To find the converter version, right-click `SPlan8ToDXF.exe` and open **Properties → Details**.

- [Ask the community](https://github.com/OopsSec/splan2dxf/discussions/categories/q-a) or look through previous answers.
- [Report a bug](https://github.com/OopsSec/splan2dxf/issues/new?template=bug.yml) if conversion fails or something is missing or misplaced.
- Can you read «Ключ» and 330 Ω in a PDF? Help test [PDF output in LibreCAD](https://github.com/OopsSec/splan2dxf/issues/61). Without CAD, try the [parts list exercise](https://github.com/OopsSec/splan2dxf/discussions/62).
- Reply to the matching test for [KOMPAS](https://github.com/OopsSec/splan2dxf/issues/36), [AutoCAD A4](https://github.com/OopsSec/splan2dxf/issues/39) or [selecting R1 in demo.dxf](https://github.com/OopsSec/splan2dxf/issues/7). Use the [CAD form](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml) for other results. Include the program version, sample and what you observed.
- [Discuss an idea](https://github.com/OopsSec/splan2dxf/discussions/categories/ideas) if you are exploring possible solutions.

**Issues and discussions are public.** Write in English or Russian. A description is enough. Remove personal details, file paths and project names from messages and screenshots. Drawings and ZIPs can contain hidden labels or images. If an example helps, create a new drawing with only the affected element and share it only if you can publish it. Follow the [security reporting instructions](.github/SECURITY.md#english) for sensitive findings.

## Русский

[Скачать для Windows x64](https://github.com/OopsSec/splan2dxf/releases/latest) · [Быстрый старт](README.ru.md#быстрый-старт) · [Поиск по обращениям](https://github.com/OopsSec/splan2dxf/issues?q=is%3Aissue)

[В браузере](https://oopssec.github.io/splan2dxf/ru/) можно обработать один файл .spl8 или .spl7 до 16 МиБ и 100 листов. Скачайте результат и полностью распакуйте ZIP, если получен архив. Если возникла ошибка, укажите браузер и его версию.

Распакуйте `SPlan8ToDXF_Win64.zip` и перетащите чертёж `.spl8` или `.spl7` на значок `SPlan8ToDXF.exe`. Программа работает на вашем компьютере. Установка и Python не нужны.

| Что случилось? | Что проверить |
| --- | --- |
| Не открывается закладка или QR-код | Сохраните [новый адрес просмотрщика](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/) и распечатайте [задание с новым QR-кодом](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#worksheet). В ZIP до версии 1.13.0 включительно остались прежние ссылки. Откройте [актуальную инструкцию](docs/START_HERE.txt). Если ставили через Scoop, [проверьте источник обновлений](docs/SCOOP.md#обновление-источника). |
| Не видно DXF | Загляните в папку с исходником. При повторной конвертации к имени добавляется `(2)`, `(3)` и так далее. У отдельных листов есть номера `_001`, `_002`. Если использовали `--zip`, ищите архив ZIP. |
| Искажены буквы в sPlan 7 | Выберите над схемой 1251 для кириллицы или 1252 для западноевропейского текста. См. [ограничения](docs/SPLAN7.md#русский). |
| Программа отклонила файл | Откройте `.spl7` напрямую (бета). Для `.spl` и неподдерживаемых вариантов сохраните копию в sPlan 8. Смена расширения не меняет формат. Если возникла ошибка с `.spl8`, запишите её текст и номер листа. |
| Не удаётся сохранить | Скопируйте чертёж в пустую папку, где вы можете создавать файлы. Запустите конвертацию копии. |
| Пропали изображения | Храните созданные `SP_*.bmp` рядом с DXF. Перед открытием листа распакуйте архив проекта целиком. |
| На схеме видно «Ключ», но поиск его не находит | В редакторе текста САПР скопируйте надпись и вставьте в поиск. Если так она нашлась, проверьте первую букву. Кириллическая К (U+041A) похожа на латинскую K (U+004B). Сверьтесь с исходником перед заменой обозначений. |
| Чертёж выглядит иначе | Измерьте в модели отрезок известной длины. Единицы модели — миллиметры. Сравните надписи, стрелки и маски с оригиналом. Проверьте предварительный просмотр печати в масштабе 1:1 без автоматической подгонки. |

[Проверка перед печатью](docs/COMPATIBILITY.md#русский) · [Лимиты файлов и ресурсов](docs/LIMITS.md#русский)

### Получить помощь или поделиться результатом

Чтобы узнать версию конвертера, щёлкните правой кнопкой мыши по `SPlan8ToDXF.exe` и откройте **Свойства → Подробно**.

- [Спросить у сообщества](https://github.com/OopsSec/splan2dxf/discussions/categories/q-a) или посмотреть готовые ответы.
- [Сообщить об ошибке](https://github.com/OopsSec/splan2dxf/issues/new?template=bug.yml), если конвертация прервалась или элемент чертежа пропал либо сместился.
- Хорошо ли видны «Ключ» и 330 Ω? Помогите проверить [печать в PDF из LibreCAD](https://github.com/OopsSec/splan2dxf/issues/61). Без САПР можно [найти ошибку в перечне элементов](https://github.com/OopsSec/splan2dxf/discussions/62).
- Оставить результат в теме [КОМПАС](https://github.com/OopsSec/splan2dxf/issues/36), [А4 в AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39) или [выбора R1 в demo.dxf](https://github.com/OopsSec/splan2dxf/issues/7). Для других проверок есть [форма отчёта](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml). Укажите версию программы, пример и что получилось.
- [Обсудить идею](https://github.com/OopsSec/splan2dxf/discussions/categories/ideas), если пока выбираете способ решения.

**Обращения и обсуждения на GitHub видны всем.** Можно писать по-русски или по-английски. Достаточно описания. Уберите из сообщений и снимков экрана личные данные, пути к файлам и названия проектов. В чертежах и архивах могут оставаться скрытые надписи и изображения. Если нужен пример, создайте отдельную схему с одним проблемным элементом и убедитесь, что её можно публиковать. О проблемах безопасности сообщайте [по отдельной инструкции](.github/SECURITY.md#русский).
