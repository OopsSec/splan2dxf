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
- `--quiet` disables dialogs and reports every output path and every error. `-o` selects the output folder. `--help` and `--version` work without input.
- Exit status is 0 for success or cancelling the picker, 1 for a conversion or file error and 2 for invalid arguments.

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
- `--quiet` отключает окна и выводит все пути и ошибки. Параметр `-o` задаёт папку результата. `--help` и `--version` работают без входного файла.
- Код 0 означает успешное завершение или отмену выбора, 1 — ошибку файла или конвертации, 2 — ошибку параметров.
