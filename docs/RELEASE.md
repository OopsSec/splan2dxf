### v1.5.0 · Offline viewer and sPlan 7 import (beta)

[Open a drawing](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/) · [Открыть схему](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/) · [Schaltplan öffnen](https://aleksandrgapeev824.github.io/splan2dxf/de/spl8-oeffnen/)

Download `SPlan8ToDXF_Win64.zip` and extract it. No installer, Python or sPlan required.

- **To view or print**, open `SPlanViewer.html` in a modern browser and drop a `.spl8` or `.spl7` file onto the page. The HTML file works offline on its own. Search across sheets, measure distances, print to PDF or save a DXF. One project up to 16 MiB and 100 sheets.
- **For batch conversion on Windows x64**, drop files or a folder onto `SPlan8ToDXF.exe`. Each sheet gets a separate DXF beside the original. Keep generated BMPs with the DXF. The executable is unsigned.
- **sPlan 7 is in beta.** Check text, line ends and junctions. Select Windows-1251 for Cyrillic or Windows-1252 for Western European text in the viewer, or use `SPlan8ToDXF.exe --encoding 1252 "Board.spl7"`. Older `.spl` files and some record types remain unsupported.

### Автономный просмотрщик и поддержка sPlan 7 (бета)

Скачайте и распакуйте `SPlan8ToDXF_Win64.zip`. Установка, Python и sPlan не нужны.

- **Для просмотра и печати** откройте `SPlanViewer.html` в современном браузере. Перетащите `.spl8` или `.spl7` в окно. Этот HTML можно передать отдельно. Без интернета работают поиск по листам, линейка, печать в PDF и сохранение DXF. Лимит на один проект — 16 МиБ и 100 листов.
- **Для пакетной конвертации в Windows x64** перетащите файлы или папку на `SPlan8ToDXF.exe`. Рядом с исходником появится отдельный DXF на каждый лист. Если появятся BMP, храните их вместе с DXF. EXE без цифровой подписи.
- **Поддержка sPlan 7 пока в бета-версии.** Сверьте текст, окончания линий и узлы. При искажении букв выберите в просмотрщике 1251 для кириллицы или 1252 для западноевропейских языков. В командной строке можно выполнить `SPlan8ToDXF.exe --encoding 1251 "Плата.spl7"`. Старый формат `.spl` и часть типов объектов пока не поддерживаются.

[Tests and limits · Проверки и ограничения](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.5.0/docs/SPLAN7.md) · [Feedback · Отзывы](https://github.com/aleksandrgapeev824/splan2dxf/discussions)
