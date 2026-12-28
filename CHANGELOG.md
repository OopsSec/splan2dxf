# Changelog · История изменений

## 1.2.0

### English

- Added `--zip` to package all sheets and shared images for transfer. Default drag and drop still writes individual DXFs.
- Added open circles and squares, filled squares, end bars, reverse arrows and a longer dashed pattern. Hollow arrows now have outlines. Marker sizing remains approximate.
- Fixed ambiguous component values, literal labels before groups, and unnamed sheet boundaries. Limited individual TEXT spans to 250 bytes in UTF-8 and UTF-16.
- Fixed viewport layer and DXF class counts. Marked planar splines, filtered collapsed paths and degenerate fills, and validated BMP headers, pixel bounds and compressed rows.
- Improved Windows multi-select and rollback after a late collision. `--quiet` prints complete lists of results and errors.

### Русский

- Добавлен режим `--zip` для пересылки листов и связанных изображений. При обычном перетаскивании по-прежнему создаются отдельные DXF.
- Добавлены пустые окружности и квадраты, закрашенные квадраты, поперечные засечки, обратные стрелки и длинный штрих. Исправлены контуры незакрашенных стрелок. Размеры маркеров остаются приблизительными.
- Исправлено чтение номиналов, подписей перед группами и границ безымянных листов. Текст каждого объекта TEXT ограничен 250 байтами в UTF-8 и UTF-16.
- Исправлены слой видового экрана, счётчики классов и признаки плоских сплайнов. Добавлены обработка вырожденных фигур и проверка заголовков, пиксельных данных и сжатых строк BMP.
- Исправлены множественный выбор и откат при конфликте файлов в Windows. Параметр `--quiet` выводит полный список результатов и ошибок.

## 1.1.1

### English

- Fixed literal angle brackets, caret and percent sequences, reflected labels and very long text.
- Fixed detection of unnamed sheets after a 104-byte footer.
- Improved Windows handling of long paths, filename collisions and the same input selected with different casing.
- Added reader boundary tests and end-to-end checks for literal formulas and reflected text. See [limits](docs/LIMITS.md#english).

### Русский

- Исправлен перенос угловых скобок, знаков степени и процента, зеркальных и очень длинных надписей.
- Исправлено распознавание безымянного листа после 104-байтового окончания предыдущего листа.
- Улучшена обработка длинных путей и совпадающих имён в Windows. Разный регистр букв при повторном выборе одного файла больше не создаёт лишнюю копию.
- Добавлены тесты граничных значений, проверка формул и отражённого текста в готовом DXF. См. [лимиты](docs/LIMITS.md#русский).

## 1.1.0

### English

- Added English and Russian interface messages, automatic language selection and `--lang en|ru`.
- Added a synthetic DXF verification suite and tests for identical drawing content across languages.
- Prepared the first open-source distribution with build instructions, an MIT license, checksums, and Windows and Linux CI.

### Русский

- Добавлены английский и русский интерфейсы с автоматическим выбором и параметром `--lang en|ru`.
- Добавлены синтетические тесты DXF и проверка одинакового содержимого чертежей при смене языка.
- Подготовлен первый открытый выпуск с инструкциями по сборке, лицензией MIT, контрольными суммами и проверками для Windows и Linux.

## 1.0.0

Initial local build with drag and drop, batch conversion, separate sheets and protection against overwriting existing drawings.

Первая локальная сборка с перетаскиванием файлов, пакетной обработкой, разделением листов и защитой от перезаписи существующих чертежей.
