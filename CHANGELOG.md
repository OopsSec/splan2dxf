# Changelog · История изменений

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
