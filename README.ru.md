# sPlan в DXF

[English](README.md) · [Deutsch](docs/QUICKSTART.de.md) · [Справка](SUPPORT.md#русский)

**splan2dxf** сохраняет каждый лист схемы ABACOM sPlan 8 (`.spl8`) или [sPlan 7](docs/SPLAN7.md#русский) (`.spl7`, бета) в отдельный редактируемый DXF. Единица измерения — миллиметр.

## Быстрый старт

[**Преобразовать схему в браузере**](https://oopssec.github.io/splan2dxf/ru/#convert). Выберите файл и скачайте результат. Если в проекте несколько листов или есть изображения, вы получите ZIP. Распакуйте его целиком и оставьте файлы BMP рядом с DXF.

Схема остаётся на вашем устройстве. В браузере и автономном HTML-просмотрщике действуют [ограничения на проект](docs/LIMITS.md#русский) — до 16 МиБ и 100 листов.

[**Скачать ZIP для Windows x64**](https://github.com/OopsSec/splan2dxf/releases/latest/download/SPlan8ToDXF_Win64.zip). У EXE **нет цифровой подписи**. Перед запуском [сверьте SHA-256 архива](docs/SIGNING.md#русский) с [контрольной суммой из того же выпуска](https://github.com/OopsSec/splan2dxf/releases/latest/download/SHA256SUMS.txt).

Распакуйте архив и перетащите файл или папку на `SPlan8ToDXF.exe`. Чертежи появятся рядом с исходниками. Для просмотра без интернета откройте `SPlanViewer.html`.

## Проверка масштаба

Преобразуйте [indicator.spl8](https://oopssec.github.io/splan2dxf/indicator.spl8) или откройте [готовый DXF](https://oopssec.github.io/splan2dxf/indicator.dxf). На [схеме А4](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#a4) между центрами клемм XT1 и XT2 должно быть **102 мм**. В AutoCAD [измерьте расстояние](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#dist) командой `_DIST` в пространстве модели.

После перемещения компонента в САПР проверьте соединения у его выводов. Провода могут остаться на прежнем месте.

<details>
<summary>AutoCAD, КОМПАС-3D и проверка DXF</summary>

В [AutoCAD](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#autocad) откройте DXF и выберите «Сохранить как», если нужна копия в DWG.

В [AutoCAD 2024 Core Console](docs/AUTOCAD.md#русский) проверили и другую схему — [demo.dxf](https://oopssec.github.io/splan2dxf/demo.dxf). Между центрами клемм получилось 34 мм. При сдвиге R1 на 5 мм между резистором и проводом образовался такой же зазор. Изменённый номинал сохранился после повторного открытия DWG.

В [КОМПАС-3D](https://oopssec.github.io/splan2dxf/ru/splan-v-kompas/) можно прочитать DXF как фрагмент FRW или вставить его в чертёж CDW. Импорт наших примеров в КОМПАС пока не подтверждён. Если штамп уже есть, в просмотрщике можно скачать [копию без рамки](https://oopssec.github.io/splan2dxf/ru/splan-v-kompas/#trial). Вместе со слоем `SP_FRAME` может исчезнуть и перечень элементов.

[Проверить DXF](https://oopssec.github.io/splan2dxf/ru/splan-v-dxf/#inspect) · [Результаты проверок в САПР](docs/COMPATIBILITY.md#русский) · [Сравнение программ](docs/COMPARISON.md#русский)

</details>

<details>
<summary>Печать, PDF и рамки ЕСКД</summary>

Для [печати в масштабе 1:1](https://oopssec.github.io/splan2dxf/ru/splan-v-pdf/) оставьте исходный формат листа и укажите 100 % в окне печати. При подгонке примера А4 под поля 5 мм без отступа под подшивку расстояние между XT1 и XT2 на бумаге уменьшится до **97,14 мм**.

В [примере А4](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#frame) можно посмотреть результат проверки [«Рамка ЕСКД»](docs/VIEWER.md#русский). Она проверяет отдельные линии рамки и основной надписи на листах А0–А4.

</details>

<details>
<summary>Выбор листов, сравнение схем и перечень элементов</summary>

В [просмотрщике](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/) нажмите «Выбрать листы», чтобы задать порядок выгрузки в DXF, XLSX, CSV или PDF.

[Сравните первые два листа](https://oopssec.github.io/splan2dxf/ru/sravnit-shemy-splan/#compare) и выберите R1 в [перечне элементов](https://oopssec.github.io/splan2dxf/ru/splan-v-excel/#sheets) на втором листе. На схеме подсветится резистор номиналом 470 Ом.

![Второй лист. Номинал R1 на схеме и в перечне — 470 Ом.](docs/overview.svg)

</details>

<details>
<summary>Учебные материалы</summary>

Для занятия без интернета распакуйте [учебный комплект (ZIP)](https://oopssec.github.io/splan2dxf/splan-lab-ru.zip) целиком и откройте `START.html` в браузере на компьютере. В комплекте есть просмотрщик, программа для проверки DXF и лист заданий для печати.

[Практикум на три минуты](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/) · [Два задания для телефона и лист с QR-кодом](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#worksheet) · [Оформление листа А4](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#eskd)

</details>

<details>
<summary>Установка через Scoop, сборка и проверка</summary>

В Windows можно [установить программу через Scoop](docs/SCOOP.md#русский). Команды ниже запускают тесты, собирают конвертер и выгружают сначала третий лист, затем первый. Выполняйте их из корня репозитория.

```sh
go test ./...
go build -buildvcs=false -trimpath -o splan2dxf .
./splan2dxf --quiet --sheets 3,1 -o out examples/variants.spl8
```

[Сборка](docs/BUILD.md#русский) · [Командная строка](docs/CLI.md#русский) · [Тесты](verification/README.md) · [Формат](docs/FORMAT.md#русский) · [Версии](docs/CHANGELOG.md) · [MIT](LICENSE) · [Сторонние компоненты](docs/NOTICES.txt)

</details>

<details>
<summary>Как сообщить о результатах проверки</summary>

Укажите версию программы и результат на учебном примере. Рабочие схемы и снимки экрана не нужны.

- [Импорт в КОМПАС-3D](https://github.com/OopsSec/splan2dxf/issues/36) — укажите формат FRW или CDW, расстояние между центрами XT1 и XT2 и отличия от PDF.
- [Обновлённая рамка А4 в AutoCAD](https://github.com/OopsSec/splan2dxf/issues/39) · [Выбор R1 мышью в demo.dxf](https://github.com/OopsSec/splan2dxf/issues/7) · [Другая проверка САПР](https://github.com/OopsSec/splan2dxf/issues/new?template=compatibility.yml)
- [Линейка и поиск в PDF на телефоне](https://github.com/OopsSec/splan2dxf/issues/17) · [Перечень элементов в Safari на iPhone и iPad](https://github.com/OopsSec/splan2dxf/issues/13)

</details>

## Где ещё почитать о проекте

- [В QElectroTech](https://github.com/qelectrotech/qelectrotech-source-mirror/pull/2403) по нашему сообщению исправили потерю элементов у нижнего края листа. В [результатах проверки](docs/COMPARISON.md#qelectrotech) показано, какие надписи и цепи удалось сохранить.
- [Awesome WebAssembly Applications](https://github.com/mcuking/Awesome-WebAssembly-Applications#online-productive-tools) рассказывает о конвертации в браузере и поддерживаемых версиях sPlan.
- [Scoop Directory](https://github.com/rasa/scoop-directory/blob/master/by-bucket.md#back_OopsSec_splan2dxf) содержит карточку пакета для Windows и ссылку на репозиторий Scoop.

[Участие в разработке](.github/CONTRIBUTING.md#русский) · [План развития](docs/ROADMAP.md#русский) · [Предложить улучшение](https://github.com/OopsSec/splan2dxf/discussions/categories/ideas)
