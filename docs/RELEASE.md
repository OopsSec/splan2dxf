**English** · Download `SPlan8ToDXF_Win64.zip` below and extract it. Drop one or more sPlan 8 drawings onto `SPlan8ToDXF.exe` or double-click to choose them. Each sheet becomes a DXF beside the original. Keep generated BMPs with the DXF. No installer, Python, sPlan or AutoCAD needed. Windows x64 only. The executable is unsigned.

**Русский** · Скачайте и распакуйте `SPlan8ToDXF_Win64.zip`. Перетащите файлы sPlan 8 на `SPlan8ToDXF.exe` или запустите программу двойным щелчком. DXF появится рядом с исходником, по файлу на каждый лист. Если появятся BMP, храните их вместе с DXF. Установка, Python, sPlan и AutoCAD для конвертации не нужны. Сборка для Windows x64 без цифровой подписи.

Only supported `.spl8` layouts are accepted. Check fonts and curves before printing.

Поддерживаются известные варианты `.spl8`. Перед печатью проверьте шрифты и кривые.

### v1.2.0

Run `SPlan8ToDXF.exe --zip "Board.spl8"` for a single archive with all sheets and images. This release improves endpoint symbols, dashed lines, long text and handling of damaged BMPs. It also fixes ambiguous labels and cleanup after Windows file collisions. [Compatibility](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.2.0/docs/COMPATIBILITY.md#english)

Команда `SPlan8ToDXF.exe --zip "Плата.spl8"` собирает листы и картинки в один архив. Улучшены окончания линий, штрихи и длинные подписи. Исправлены разбор неоднозначных надписей, обработка повреждённых BMP и откат при конфликте имён в Windows. [Совместимость](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.2.0/docs/COMPATIBILITY.md#русский)
