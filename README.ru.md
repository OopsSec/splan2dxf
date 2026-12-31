# sPlan в DXF

[English](README.md) · [Deutsch](docs/QUICKSTART.de.md) · [Справка](SUPPORT.md#русский)

**splan2dxf** переводит схемы ABACOM sPlan 8 (`.spl8`) и [sPlan 7](docs/SPLAN7.md#русский) (`.spl7`, бета) в редактируемый DXF для AutoCAD. Файлы остаются на вашем устройстве.

## Быстрый старт

[**Преобразовать в браузере**](https://oopssec.github.io/splan2dxf/ru/) или [**скачать ZIP для Windows x64**](https://github.com/OopsSec/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip).

В Windows распакуйте архив и перетащите файл или папку на `SPlan8ToDXF.exe`. Рядом с исходником появится по одному DXF на лист. Для просмотра без интернета откройте `SPlanViewer.html`.

**[Как перенести схему из sPlan в Автокад?](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#autocad)** Откройте DXF в AutoCAD и измерьте известный отрезок в модели командой `_DIST`. В [примере на А4](https://oopssec.github.io/splan2dxf/indicator.dxf) между центрами XT1 и XT2 должно быть 102 мм. Если нужен DWG, сохраните копию через «Сохранить как». [Проверить масштаб](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#dist).

В [тесте AutoCAD 2024 Core Console](docs/AUTOCAD.md#русский) между центрами клемм в [demo.dxf](https://oopssec.github.io/splan2dxf/demo.dxf) получилось **34 мм**. После сохранения и открытия DWG новый номинал резистора сохранился. При сдвиге R1 между резистором и проводом остался зазор. [Помочь проверить обновлённую рамку А4 в AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39).

**[Как перенести схему из sPlan в КОМПАС-3D?](https://oopssec.github.io/splan2dxf/ru/splan-v-kompas/)** Скачайте DXF и прочитайте его в графический документ. Фрагмент FRW или чертёж CDW сохраняет сам КОМПАС. Если в чертеже уже есть штамп, в веб-просмотрщике доступна отдельная копия **DXF без рамки** для листов со слоем SP_FRAME. На этом слое может быть и перечень.

**Нужна проверка в КОМПАС.** Линии, заливки и текст могут отличаться. [Попробуйте А4 без своих файлов](https://oopssec.github.io/splan2dxf/ru/splan-v-kompas/#trial) и сообщите версию программы, размер между XT1 и XT2 и отличия от PDF.

<a href="https://oopssec.github.io/splan2dxf/ru/sravnit-shemy-splan/#compare"><img src="docs/overview.svg" width="840" alt="Выбран лист 2. Номинал R1 на схеме и в перечне совпадает, 470 Ом. Открыть сравнение двух листов."></a>

Щелчок по схеме откроет сравнение первых двух листов. В [перечне элементов](https://oopssec.github.io/splan2dxf/ru/splan-v-excel/#sheets) нажмите **R1** на втором листе. На схеме подсветится обозначение резистора **470 Ом**.

**Для преподавателей.** Скачайте [учебный комплект для работы без интернета (ZIP)](https://oopssec.github.io/splan2dxf/splan-lab-ru.zip), распакуйте архив целиком и откройте `START.html` в браузере на компьютере. Внутри есть просмотрщик, программа для проверки DXF и лист заданий для печати. Если студенты работают на телефонах, [скопируйте два онлайн-задания для группы](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#worksheet).

## Перед печатью

Откройте [пример А4](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#frame) и измерьте расстояние между центрами клемм XT1 и XT2. В модели должно быть **102 мм**. При подгонке под А4 с полями по 5 мм на бумаге получится около **97,14 мм**. Чтобы [сохранить PDF в масштабе 1:1](https://oopssec.github.io/splan2dxf/ru/splan-v-pdf/), оставьте исходный формат и при печати укажите 100 %.

На листах А0–А4 [«Рамка ЕСКД»](docs/VIEWER.md#русский) проверяет отдельные линии рамки и основной надписи. Если в САПР перемещали компонент, проверьте соединения у его выводов. Провод может остаться на прежнем месте.

<details>
<summary>Просмотр, учебные материалы и совместимость с САПР</summary>

- [Откройте схему](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/) и нажмите «Выбрать листы», чтобы задать порядок выгрузки в DXF, XLSX, CSV или PDF.
- Распаковывайте ZIP целиком. Оставляйте изображения BMP рядом с DXF.
- [Проверьте DXF](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#inspect) или посмотрите [результаты проверок в разных САПР](docs/COMPATIBILITY.md#русский).
- [Практикум на три минуты](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/) · [Задание с QR-кодом для печати](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#worksheet) · [Разбор оформления листа А4](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#eskd)
- Ограничения сайта и автономного просмотрщика — 16 МиБ и 100 листов на проект. [Все ограничения](docs/LIMITS.md#русский) · [Другие программы](docs/COMPARISON.md#русский)
- У EXE для Windows нет цифровой подписи. [Как проверить архив](docs/SIGNING.md#русский) · [Установка через Scoop](docs/SCOOP.md#русский)

</details>

<details>
<summary>Сборка и проверка консольной версии</summary>

Из корня репозитория запустите тесты и выгрузите сначала третий лист, затем первый.

```sh
go test ./...
go build -buildvcs=false -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Сборка](docs/BUILD.md#русский) · [Командная строка](docs/CLI.md#русский) · [Тесты](verification/README.md) · [Формат](docs/FORMAT.md#русский) · [Версии](docs/CHANGELOG.md) · [MIT](LICENSE) · [Сторонние компоненты](docs/NOTICES.txt)

</details>

## Как помочь

[Сообщите результат проверки в САПР](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml). Укажите версию программы и расстояние между клеммами в учебном примере. На телефоне можно [проверить линейку и поиск по PDF](https://github.com/OopsSec/splan2dxf/issues/17).

[Участие в разработке](.github/CONTRIBUTING.md#русский) · [План развития](docs/ROADMAP.md#русский) · [Предложить улучшение](https://github.com/OopsSec/splan2dxf/discussions/categories/ideas)
