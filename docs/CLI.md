# Command line / Командная строка

## English

In Windows Command Prompt, use `start /wait` to wait for the GUI executable. Put all options before input paths.

```bat
start "" /wait SPlan8ToDXF.exe --quiet --lang en -o "DXF" "My drawings"
echo %ERRORLEVEL%
```

- `--encoding auto` detects the code page for each sPlan 7 project. For Cyrillic try `SPlan8ToDXF.exe --encoding 1251 "Board.spl7"`. Use `1252` for Western European text. The viewer has the same options above the drawing. sPlan 8 always uses Unicode.
- `--lang en` and `--lang ru` override language detection for this run. The default is Russian on Russian-language systems and English otherwise. Windows supplies the native button labels.
- `--librecad` selects the LibreCAD `lc_opengost-ar` text style and standard line pattern names. In the browser, tick the LibreCAD option before choosing a file. [Test results](COMPATIBILITY.md#english)
- `--zip` creates one archive per project. Existing archives are kept.
- `--quiet` disables dialogs and reports every output path and every error. For loose DXF files it also lists each required BMP path once, including reused images. Keep these images beside the DXF files. `-o` selects the output folder. `--help` and `--version` work without input.
- Exit status is 0 for success or cancelling the picker, 1 for a conversion or file error and 2 for invalid arguments.

### Export selected sheets

```bat
start "" /wait SPlan8ToDXF.exe --quiet --sheets "3,1-2" --zip "Board.spl8"
```

`Board.zip` will contain `Sheet_003.dxf`, `Sheet_001.dxf` and `Sheet_002.dxf` in that order, plus any images used by those sheets. Without `--zip`, selecting sheet 3 of a three-sheet project writes `Board_003.dxf`.

Numbers start at 1. Use `"5-3"` for descending order or `"*"` for all sheets (the default). Repeated numbers and invalid ranges stop the command with exit code 2. The converter reads each whole project before exporting. If a sheet is missing, it skips that project, processes the remaining files and returns 1.

### Export an Excel workbook

```bat
start "" /wait SPlan8ToDXF.exe --quiet --xlsx --sheets "3,1" -o out "Board.spl8"
```

The command writes `out\Board_parts.xlsx` with sheet 3 first. Omit `--sheets` for the entire project.

- **Components** lists each record and flags missing or repeated references on the same sheet.
- **Counts** groups matching letter prefixes and exact values separately for each sheet. A blank quantity means the row needs review. Check packages and assembly variants before ordering.

A folder produces one workbook per project with component records. Projects without records have no output and set the final exit code to 1. Existing files are kept. Combining `--xlsx` with `--zip` or `--librecad` returns 2. The workbook uses the CLI language. [Workbook limits](LIMITS.md#viewer)

## Русский

В командной строке Windows используйте `start /wait`, чтобы дождаться завершения графической программы. Указывайте параметры перед путями.

```bat
start "" /wait SPlan8ToDXF.exe --quiet --lang ru -o "DXF" "Мои схемы"
echo %ERRORLEVEL%
```

- `--encoding auto` определяет кодировку для каждого проекта sPlan 7. Если кириллица искажена, попробуйте `SPlan8ToDXF.exe --encoding 1251 "Плата.spl7"`. Для западноевропейского текста укажите `1252`. В просмотрщике кодировку можно сменить над схемой. В sPlan 8 всегда используется Unicode.
- `--lang ru` и `--lang en` задают язык для одного запуска. По умолчанию на русскоязычных системах выбран русский, на остальных — английский. Подписи стандартных кнопок определяет Windows.
- `--librecad` включает стиль текста `lc_opengost-ar` и стандартные имена типов линий для LibreCAD. В браузере поставьте флажок LibreCAD перед выбором файла. [Результаты проверки](COMPATIBILITY.md#русский)
- `--zip` создаёт отдельный архив для каждого проекта. Существующие архивы сохраняются.
- `--quiet` отключает окна и выводит все пути и ошибки. При выгрузке DXF без архива каждый путь к нужному BMP указан один раз, даже если файл уже был в папке. Переносите эти изображения вместе с чертежами. Параметр `-o` задаёт папку результата. `--help` и `--version` работают без входного файла.
- Код 0 означает успешное завершение или отмену выбора, 1 — ошибку файла или конвертации, 2 — ошибку параметров.

### Как выгрузить отдельные листы

```bat
start "" /wait SPlan8ToDXF.exe --quiet --sheets "3,1-2" --zip "Плата.spl8"
```

В архиве `Плата.zip` будут файлы `Sheet_003.dxf`, `Sheet_001.dxf`, `Sheet_002.dxf` в указанном порядке и изображения с этих листов. При выборе только третьего листа из трёх без `--zip` получится `Плата_003.dxf`.

Нумерация начинается с 1. Для обратного порядка укажите `"5-3"`, для всех листов — `"*"` или опустите параметр. Повтор номера и ошибка в записи диапазона останавливают команду с кодом 2. Перед экспортом программа читает каждый проект целиком. Если нужного листа нет, программа пропустит этот проект, обработает остальные файлы и вернёт код 1.

### Как получить таблицу Excel

```bat
start "" /wait SPlan8ToDXF.exe --quiet --xlsx --sheets "3,1" -o out "Плата.spl8"
```

Команда запишет `out\Плата_parts.xlsx`, начиная с третьего листа. Для всего проекта опустите `--sheets`.

- На вкладке **Компоненты** видны все записи, пропуски и повторы обозначений в пределах листа.
- На вкладке **Количество** для каждого листа отдельно подсчитаны позиции с одинаковой буквенной частью обозначения и значением. Пустое количество означает, что запись нужно проверить. Перед заказом сверьте корпуса и варианты сборки.

Если передать папку, программа создаст по книге на каждый проект с компонентами. Проекты без записей компонентов пропускаются с итоговым кодом 1. Существующие файлы сохраняются. Сочетание `--xlsx` с `--zip` или `--librecad` даёт код 2. Язык таблицы совпадает с языком программы. [Ограничения](LIMITS.md#viewer)
