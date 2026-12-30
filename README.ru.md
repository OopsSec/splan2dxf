# sPlan в DXF

[**В DXF**](https://aleksandrgapeev824.github.io/splan2dxf/ru/) · [**Просмотр**](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/) · [**Windows x64**](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip)

[English](README.md) · [Deutsch](docs/QUICKSTART.de.md) · [Справка](SUPPORT.md#русский)

**splan2dxf** переводит схемы ABACOM sPlan 8 (`.spl8`) и sPlan 7 (`.spl7`, бета) в редактируемый DXF для AutoCAD. Файлы остаются на устройстве.

<a href="https://aleksandrgapeev824.github.io/splan2dxf/ru/sravnit-shemy-splan/#compare"><img src="docs/overview.svg" width="840" alt="Сравнить первые два листа схемы. Номинал R1 изменён с 330 до 470 Ом."></a>

## Быстрый старт

**[В браузере](https://aleksandrgapeev824.github.io/splan2dxf/ru/)** выберите схему и скачайте DXF. Если получили ZIP, распакуйте его целиком.

**В Windows** распакуйте архив и перетащите файл или папку на `SPlan8ToDXF.exe`. DXF появится рядом с исходником. Для просмотра без интернета откройте `SPlanViewer.html`. [Установка через Scoop](docs/SCOOP.md#русский).

**[Откройте перечень элементов](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-excel/#sheets)** и нажмите R1 на втором листе. На схеме подсветится обозначение резистора 470 Ом. Выберите листы в нужном порядке для выгрузки в Excel, CSV, DXF или [PDF](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-pdf/).

[Сравнить схемы](https://aleksandrgapeev824.github.io/splan2dxf/ru/sravnit-shemy-splan/) · [Проверить DXF](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#inspect) · [Практикум на 3 минуты](https://aleksandrgapeev824.github.io/splan2dxf/ru/praktikum-splan/) · [Ограничения](docs/LIMITS.md#русский)

**[Проверить рамку А4](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#frame)**. Под своей схемой А0–А4 откройте «Рамка ЕСКД». Нажмите на строку с разрывом, чтобы приблизить его. [Что проверяется](docs/VIEWER.md#русский).

**Для занятия** [распечатайте задание с QR-кодом](https://aleksandrgapeev824.github.io/splan2dxf/ru/praktikum-splan/#worksheet) и [разберите размеры рамки и перечня по ЕСКД](https://aleksandrgapeev824.github.io/splan2dxf/ru/praktikum-splan/#eskd). На телефоне [проверьте линейку и поиск по PDF](https://github.com/aleksandrgapeev824/splan2dxf/issues/17).

<details>
<summary><strong>Сборка, тесты и участие в разработке</strong></summary>

```sh
go test ./...
go build -buildvcs=false -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Сборка](docs/BUILD.md#русский) · [Тесты](verification/README.md) · [Формат](docs/FORMAT.md#русский) · [Участие в разработке](.github/CONTRIBUTING.md#русский) · [Версии](docs/CHANGELOG.md) · [MIT](LICENSE) · [Сторонние компоненты](docs/NOTICES.txt)

[Кодировки SPL7](docs/SPLAN7.md#русский) · [Командная строка](docs/CLI.md#русский) · [Совместимость](docs/COMPATIBILITY.md#русский) · [Другие программы](docs/COMPARISON.md#русский) · [Подпись EXE](docs/SIGNING.md#русский)

</details>

[План развития](docs/ROADMAP.md#русский) · [Рассказать о проверке в САПР](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) · [Предложить улучшение](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas)
