### Selected sheets, component CSV and offline DXF checks

Extract `SPlan8ToDXF_Win64.zip`. Drop files or a folder onto `SPlan8ToDXF.exe` to convert all sheets. The executable is unsigned. SPL7 support is in beta.

- In `SPlanViewer.html`, enter `3,1` to export those sheets in that order as DXF, CSV or PDF. [Try it on three sheets](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#sheets). For the command line, use `SPlan8ToDXF.exe --sheets 3,1 --zip "Board.spl8"`.
- CSV lists each recorded component separately. Check repeated designators and blank values before ordering parts.
- Open `DXFCheck.html` and drop two text DXFs to compare units and object counts by type. Check geometry separately.

### Выбор листов, перечень компонентов и проверка DXF без интернета

Распакуйте `SPlan8ToDXF_Win64.zip`. Для конвертации всех листов перетащите файлы или папку на `SPlan8ToDXF.exe`. У EXE нет цифровой подписи. Поддержка SPL7 пока в бета-версии.

- В `SPlanViewer.html` введите `3,1`, чтобы выгрузить третий и первый листы в DXF, CSV или PDF. [Открыть пример](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#sheets). В командной строке выполните `SPlan8ToDXF.exe --sheets 3,1 --zip "Плата.spl8"`.
- В CSV каждое вхождение компонента занимает отдельную строку. Перед закупкой проверьте повторные обозначения и пустые значения.
- Откройте `DXFCheck.html` и перетащите два текстовых DXF. Программа сравнит единицы измерения и число объектов каждого типа. Геометрию сверьте отдельно.

[Практикум · Quick lab · Kurzübung](https://github.com/aleksandrgapeev824/splan2dxf/blob/v1.9.0/docs/PRACTICE.md) · [Tests / Проверки](https://github.com/aleksandrgapeev824/splan2dxf/tree/v1.9.0/verification) · [Help / Помощь](https://github.com/aleksandrgapeev824/splan2dxf/blob/main/SUPPORT.md)
