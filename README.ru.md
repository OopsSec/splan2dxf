# sPlan в DXF

[English](README.md) · [Deutsch](docs/QUICKSTART.de.md)

**splan2dxf** открывает электрические схемы ABACOM sPlan 8 (`.spl8`) и sPlan 7 (`.spl7`, бета) и сохраняет их в редактируемый DXF для AutoCAD. Чертёж обрабатывается на вашем устройстве.

[Перевести в DXF](https://aleksandrgapeev824.github.io/splan2dxf/ru/) · [Посмотреть схему](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/) · [Скачать для Windows x64](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip)

## Быстрый старт

- **В браузере** выберите файл и скачайте DXF или ZIP. В просмотрщике можно [сравнить две версии](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#compare), найти надпись на любом листе, измерить расстояние и [сохранить sPlan в PDF](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-pdf/) в масштабе 1:1 или с подгонкой под бумагу.
- **В Windows** распакуйте архив и перетащите файл или папку на `SPlan8ToDXF.exe`. Для каждого листа появится отдельный DXF рядом с исходником. Программа сохраняет предыдущие копии. Для просмотра без интернета откройте `SPlanViewer.html`.

Просмотрщик принимает проекты до 16 МиБ и 100 листов, EXE — до 256 МиБ и 10 000 листов. [Все ограничения](docs/LIMITS.md#русский) · [Кодировки sPlan 7](docs/SPLAN7.md#русский)

## Как проверить чертёж

[![Три цепи индикации с независимыми выключателями](examples/circuit.svg)](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#a4)

[Открыть учебный лист А4](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#a4) · [SPL8](https://aleksandrgapeev824.github.io/splan2dxf/indicator.spl8) · [DXF](https://aleksandrgapeev824.github.io/splan2dxf/indicator.dxf) · [PDF](examples/indicator.pdf) · [Оформление по ЕСКД](examples/README.md#русский)

Измерьте расстояние между центрами XT1 и XT2. Должно получиться **102 мм**. Попробуйте переместить R1 вместе с подписями. В DXF сохраняются графика, слои и группы. Список электрических соединений не экспортируется.

Перед печатью сверьте с оригиналом надписи, заливки и концы линий. Оставьте файлы BMP рядом с DXF. [Проверить DXF до и после сохранения](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#inspect) · [Совместимость](docs/COMPATIBILITY.md#русский) · [Сравнение программ](docs/COMPARISON.md#русский)

## Разработка

```sh
go test ./...
go build -trimpath -o splan2dxf .
./splan2dxf --quiet -o out examples/indicator.spl8
```

[Сборка](docs/BUILD.md#русский) · [Командная строка](docs/CLI.md#русский) · [Тесты](verification/README.md) · [Формат](docs/FORMAT.md#русский) · [Версии](CHANGELOG.md)

[Сообщить об ошибке](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=bug.yml) · [Предложить улучшение](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas) · [Участие в разработке](CONTRIBUTING.md#русский) · [Помощь](SUPPORT.md#русский)

[Лицензия MIT](LICENSE) · [Сторонние компоненты](NOTICES.txt). Независимый проект, не связан с ABACOM и Autodesk.
