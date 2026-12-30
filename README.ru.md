# sPlan в DXF

[**Открыть схему**](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/) · [**Скачать для Windows x64**](https://github.com/aleksandrgapeev824/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip) · [English](README.md) · [Deutsch](docs/QUICKSTART.de.md)

**splan2dxf** переводит электрические схемы ABACOM sPlan 8 (`.spl8`) и поддерживаемые файлы sPlan 7 (`.spl7`, бета) в редактируемый DXF для AutoCAD. Чертежи остаются на вашем устройстве.

<a href="https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#sheets"><img src="docs/overview.svg" width="840" alt="Открыть три варианта схемы с резисторами на 330, 470 и 680 Ом."></a>

## Быстрый старт

| Задача | Как сделать |
| --- | --- |
| [Перевести схему в DXF](https://aleksandrgapeev824.github.io/splan2dxf/ru/) | Выберите файл. Если в проекте несколько листов или есть изображения, распакуйте полученный ZIP целиком. |
| [Сохранить часть проекта](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#sheets) | Введите `3,1` в поле «Листы». Скачайте выбранные DXF, перечень компонентов в CSV или [сохраните PDF](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-pdf/). |
| Работать без интернета | Распакуйте архив для Windows. Перетащите файлы или папку на `SPlan8ToDXF.exe`. Для просмотра откройте `SPlanViewer.html` в браузере. |
| [Проверить DXF](https://aleksandrgapeev824.github.io/splan2dxf/ru/splan-v-dxf/#inspect) | Сравните число объектов до и после сохранения в САПР. Без интернета откройте `DXFCheck.html`. Геометрию сверьте отдельно. |

**[Практикум на две минуты](docs/PRACTICE.md#русский).** На [схеме А4](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#a4) измерьте расстояние между центрами XT1 и XT2. Должно получиться **102 мм**. В САПР проверьте, редактируются ли надписи и перемещаются ли они вместе с обозначениями.

[Ограничения](docs/LIMITS.md#русский) · [Кодировки SPL7](docs/SPLAN7.md#русский) · [Командная строка](docs/CLI.md#русский) · [Совместимость](docs/COMPATIBILITY.md#русский) · [Сравнение программ](docs/COMPARISON.md#русский)

<details>
<summary><strong>Сборка, тесты и участие в разработке</strong></summary>

```sh
go test ./...
go build -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Сборка](docs/BUILD.md#русский) · [Тесты](verification/README.md) · [Формат](docs/FORMAT.md#русский) · [Участие в разработке](.github/CONTRIBUTING.md#русский) · [Версии](docs/CHANGELOG.md) · [MIT](LICENSE) · [Сторонние компоненты](docs/NOTICES.txt)

</details>

[Рассказать о проверке в САПР](https://github.com/aleksandrgapeev824/splan2dxf/issues/new?template=compatibility.yml) · [Предложить улучшение](https://github.com/aleksandrgapeev824/splan2dxf/discussions/categories/ideas) · [Помощь](SUPPORT.md#русский)
