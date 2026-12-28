# SPLAN80 → DXF

[English](#english) · [Русский](#русский)

## English

These notes describe how the converter interprets the files it supports. Some fields are inferred from examples. See [reader.go](../reader.go) for byte boundaries and [dxf.go](../dxf.go) for rendering decisions.

### Reading a sheet

The reader accepts the signature `07 53 50 4C 41 4E 38 30`. Numbers are little-endian. Points use two 32-bit floats in tenths of a millimetre. Text starts with a signed 32-bit count of UTF-16LE code units. Font names use a 32-bit length followed by a second, one-byte length and Latin-1 bytes.

Sheet, object, child and variable point counts store the **last index**. String lengths and multiline row counts store the **actual count**. Sheet dimensions are read as height then width in millimetres. Each footer starts with eight `FF` bytes and occupies 102 or 104 bytes. The reader checks the next sheet header or the end of the file.

Most records start with a 24-byte header including the type. Groups and components start directly with a type and child index. A component also has two text records without type bytes for the designator and value. Unknown types stop conversion of the source file with a byte offset.

### Export decisions

Each sheet produces one DXF 2010 (`AC1024`). Model coordinates are `(x / 10, sheet_height_mm - y / 10)`. Entity XDATA under `SPLAN8` records the source offset, kind, role and subindex.

| Type, decimal | Output and limits |
| --- | --- |
| 1 | Full circles use `CIRCLE`. Other arcs and ellipses retain sampled vertices. |
| 2, 5 | Rectangles and polygons use closed polylines, solid hatches or white-background masks as applicable. |
| 3, 10, 11 | Editable `TEXT` with Arial substitution. Frame direction controls rotation. Row spacing and character widths are estimates. Blank rows keep their place. |
| 4, 12 | Lines and polylines. Four-point Bézier curves use cubic splines. Marker sizes and some dash patterns are approximate. |
| 6, 7 | DXF groups. Hidden component labels go on an off, non-plotting layer. |
| 8 | Filled junction dots. Electrical connectivity is not inferred. |
| 9 | A length-prefixed BMP inside a zlib stream becomes an external `IMAGE` reference. Keep the BMP beside the DXF. |

### Extending support

Create a small synthetic record in [reader_test.go](../reader_test.go). Follow it with a known line to catch alignment errors. Test truncation and invalid counts before adding the mapping in [dxf_test.go](../dxf_test.go). Check coordinates, layer, entity type and warnings. Keep user data out of fixtures. Run `go test ./...` and `go vet ./...`. Compare the result with a reference print when available.

## Русский

Здесь описано, как конвертер читает поддерживаемые файлы. Назначение части полей установлено по примерам. Границы записей заданы в [reader.go](../reader.go), правила построения чертежа — в [dxf.go](../dxf.go).

### Чтение листа

Сигнатура файла — `07 53 50 4C 41 4E 38 30`. Числа записаны младшим байтом вперёд. Точка хранится как пара 32-битных чисел с плавающей запятой в десятых долях миллиметра. Перед текстом стоит 32-битное знаковое число кодовых единиц UTF-16LE. Для имени шрифта длина указана дважды, в четырёх байтах и в одном, затем идут байты Latin-1.

Для листов, объектов, вложенных элементов и массивов точек переменной длины записан **индекс последнего элемента**. Для строк и количества строк в текстовом блоке записано **фактическое количество**. Сначала читается высота листа, затем ширина в миллиметрах. Конец листа занимает 102 или 104 байта и начинается с восьми байтов `FF`. Конвертер проверяет заголовок следующего листа или конец файла.

У большинства объектов заголовок занимает 24 байта вместе с типом. У групп и компонентов сразу за типом идёт индекс последнего дочернего элемента. У компонента есть две дополнительные текстовые записи без байта типа для обозначения и номинала. При неизвестном типе конвертер останавливает обработку файла и сообщает смещение в байтах.

### Экспорт

Каждый лист сохраняется в отдельный DXF 2010 (`AC1024`). Координаты в пространстве модели вычисляются по формуле `(x / 10, высота_листа_мм - y / 10)`. В расширенных данных XDATA с именем `SPLAN8` сохраняются смещение исходной записи, тип, назначение и индекс элемента.

| Тип в десятичной записи | Результат и ограничения |
| --- | --- |
| 1 | Полная окружность становится `CIRCLE`. Для остальных дуг и эллипсов используются сохранённые вершины. |
| 2, 5 | Для прямоугольников и многоугольников используются замкнутые полилинии, сплошная заливка или маска белого фона. |
| 3, 10, 11 | Надписи остаются редактируемыми объектами `TEXT`. Шрифт заменяется на Arial. Поворот задаёт рамка. Ширина символов и межстрочный интервал приблизительны. Пустые строки сохраняют своё место. |
| 4, 12 | Отрезки и полилинии. Кривые Безье с четырьмя точками становятся кубическими сплайнами. Размеры маркеров и часть штриховых линий воспроизводятся приблизительно. |
| 6, 7 | Группы DXF. Скрытые подписи компонентов попадают на выключенный слой без печати. |
| 8 | Точки соединения с заливкой. Конвертер не вычисляет электрические связи. |
| 9 | Поток zlib содержит длину и данные BMP. В DXF создаётся внешняя ссылка `IMAGE`. Файл BMP нужно хранить рядом с чертежом. |

### Как добавить поддержку объекта

Создайте короткий искусственный пример в [reader_test.go](../reader_test.go). Поместите после новой записи известный отрезок, чтобы обнаружить ошибку в её длине. Проверьте обрыв файла и неверные счётчики. В [dxf_test.go](../dxf_test.go) проверьте координаты, слой, тип объекта и предупреждения. Исключите из тестов пользовательские данные. Запустите `go test ./...` и `go vet ./...`. Если есть эталонная распечатка, сравните её с полученным чертежом.

## Line ends · Окончания линий

The two end codes are bytes 5 and 6 of the path tail (zero-based). The mapping of codes 6, 7 and 12 is inferred from [OpenLoch's documented order](https://github.com/denizkoekden/OpenLoch/blob/302b4239e5268c97eb66c2a51151b0284ec4b8af/docs/modules/schematic.md#L96). Synthetic examples check the resulting geometry and draw order. Actual marker sizes need comparison to a reference print.

Коды концов линии лежат в байтах со смещениями 5 и 6 от начала хвоста записи. Для кодов 6, 7 и 12 использован порядок, описанный в документации OpenLoch. Синтетические примеры проверяют геометрию и последовательность отрисовки. Для уточнения размеров нужен эталон из sPlan.

| Code | Shape / Вид | DXF |
| --- | --- | --- |
| 6 | Hollow diamond / Полый ромб | WIPEOUT + LWPOLYLINE |
| 7 | Filled diamond / Закрашенный ромб | SOLID |
| 12 | Reverse hollow triangle / Обратный полый треугольник | WIPEOUT + LWPOLYLINE |
