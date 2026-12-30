# Indicator / Блок индикации

[English](#english) · [Русский](#русский) · [SPL8](indicator.spl8) · [DXF](indicator.dxf) · [SVG](indicator.svg) · [PDF](indicator.pdf)

<a href="indicator.pdf"><img src="indicator.svg" width="485" alt="Three indicator branches and a parts list / Схема блока индикации и перечень элементов"></a>

## English

[Open the drawing](https://oopssec.github.io/splan2dxf/spl8-viewer/#a4). The A4 exercise has three switched LEDs, 11 groups and 66 editable labels. Hide `SP_FRAME` to isolate the circuit. Check **102 mm** between XT1 and XT2, then change R1 from 330 to 470 ohms. Update the parts list separately.

[Explore the frame, parts list and title block](https://oopssec.github.io/splan2dxf/splan-lab/#eskd). The [checks](../verification/eskd.py) cover selected dimensions in a paper drawing, including the A4 sheet ([GOST 2.301-68, table 1][size]), frame, title block outline and designation box ([GOST R 2.104-2023, annex B][form]) and parts grid ([GOST 2.701-2008, §5.7][list]). We also check the text in the parts list cells and measure 13 strokes in the rendered PDF. The frame is 0.7 mm thick, a wire is 0.4 mm and a row divider is 0.3 mm. The DXF requests Arial. The saved PDF embeds a subset of Liberation Sans.

The top left box (26) repeats the document number from box 2 rotated by 180° on A4. The dot before Э3 is a permitted separator under [GOST R 2.201-2023, §§4.6 and 6.1.5][number]. The document number is illustrative. The example omits copy and approval details and part specifications. An electronic ESKD design document requires a separate parts list. The generated SPL8 was checked with the independent QElectroTech reader. It has not been verified in the sPlan editor.

The smaller [test drawing](demo.spl8) checks colours, fills and groups. Compare [its DXF](demo.dxf) with [the illustration](demo.svg). The two terminals are **34 mm** apart. In the [three-sheet project](variants.spl8), search for 470 and print `1,3`. The PDF should contain the 330 and 680 ohm versions.

## Русский

[Открыть лист А4](https://oopssec.github.io/splan2dxf/ru/otkryt-spl8/#a4). Отключите слой `SP_FRAME`, чтобы оставить только схему. Между центрами XT1 и XT2 должно быть **102 мм**. Измените номинал R1 с 330 на 470 Ом. В перечне вынесите R1 в отдельную строку, а в общей оставьте R2 и R3.

[Показать размеры на листе](https://oopssec.github.io/splan2dxf/ru/praktikum-splan/#eskd). В DXF 11 групп и 66 редактируемых надписей. Исходник проверен модулем чтения QElectroTech. Проверки в редакторе sPlan не было.

[Цветной пример](demo.spl8) и [его DXF](demo.dxf) нужны для проверки заливок и групп. Здесь между клеммами **34 мм**. В [проекте из трёх листов](variants.spl8) найдите 470 и отправьте на печать `1,3`. В PDF останутся варианты на 330 и 680 Ом.

### Что проверяем на учебном листе

| Участок | Что сверяет [автотест](../verification/eskd.py) | Основание |
| --- | --- | --- |
| Лист А4 | Книжная ориентация, 210 × 297 мм. Рамка отстоит слева на 20 мм, с остальных сторон на 5 мм | [ГОСТ 2.301-68, табл. 1][size], [ГОСТ Р 2.104-2023, приложение Б][form] |
| Основная надпись | Контур формы 1 размером 185 × 55 мм и границы графы 2. В DXF высота обозначения УЧ.001.Э3 в графе 2 равна 7 мм. В графе 26 оно повёрнуто на 180°, высота 5 мм | [ГОСТ Р 2.104-2023, табл. 1 и Б.1, Б.5][form] |
| Перечень элементов | Ширина граф 20, 110, 10 и 45 мм. Высота головки 15 мм. В образце шесть строк по 8 мм, зазор до основной надписи 12 мм. Проверяем обозначения и количество для 11 групп DXF | [ГОСТ 2.701-2008, пп. 5.7.2, 5.7.3, 5.7.6, рис. 4][list] |
| Линии и надписи DXF | В оформлении применены линии 0,7 и 0,3 мм. Связи и контуры условных обозначений выполнены линиями 0,4 мм. Номинальные высоты текста 2,5, 3,5, 5 и 7 мм | [ГОСТ 2.303-68](https://normadocs.ru/gost_2.303-68), [ГОСТ 2.701-2008, пп. 5.4.3 и 5.5.1][list], [ГОСТ 2.304-81, п. 2.2][font] |

На А4 в графе 26 вверху слева повторяют обозначение из графы 2 с поворотом на 180°. В образце графа 26 имеет ширину 70 мм и высоту 14 мм при минимуме 7 мм. Положение «Формат А4» внутри рамки допускает [п. Б.8][form]. В условном обозначении УЧ.001.Э3 перед кодом вида документа поставлена точка по [ГОСТ Р 2.201-2023, пп. 4.6 и 6.1.5][number].

В отрисованном PDF проверяем текст ячеек перечня и измеряем толщину 13 штрихов, в том числе восьми линий инвентарных граф и двух разделителей графы «Лит.». На верхней рамке получаем 0,7 мм, на проводе к R1 — 0,4 мм, на границе первых двух строк перечня — 0,3 мм. При печати с подгонкой размеры изменятся.

В DXF стиль запрашивает Arial, в сохранённый PDF встроен набор использованных знаков Liberation Sans. При подстановке шрифта проверьте надписи в своей САПР. [ГОСТ 2.304-81, п. 2.1][font] допускает применение компьютерных шрифтов при обеспечении их хранения и передачи.

### Что проверить вручную

- Э3 — код электрической принципиальной схемы. Схема выполняется без соблюдения масштаба. Размеры листа и расстояния в DXF даны в миллиметрах. См. [ГОСТ 2.701-2008, пп. 4.4 и 5.3.1][list].
- Номинал 330 Ом на схеме можно указать числом 330 по [ГОСТ 2.702-2011, п. 5.3.20](https://normadocs.ru/gost_2.702-2011). Сверьте положение надписей над элементами по [ГОСТ 2.702-2011, п. 5.3.11](https://normadocs.ru/gost_2.702-2011) и буквенные коды по [ГОСТ 2.710-81](https://normadocs.ru/gost_2.710-81).
- Для R1–R3 взяты прямоугольники 10 × 4 мм по [ГОСТ 2.728-74, табл. 6](https://normadocs.ru/gost_2.728-74). У HL1–HL3 две стрелки излучения по [ГОСТ 2.730-73, табл. 5](https://normadocs.ru/gost_2.730-73). Контакты SA1–SA3 и зажимы XT1, XT2 см. в [ГОСТ 2.755-87](https://normadocs.ru/gost_2.755-87).

**Для выпуска документации** потребуются обозначение документа, реквизиты утверждения, проверка графы 31 и ссылки на документы для деталей. В образце обозначение условное, графа «Копировал» отсутствует. Для электронной конструкторской документации перечень выполняют отдельно по [ГОСТ 2.701-2008, пп. 5.7.1–5.7.2][list]. Конвертер сохраняет оформление исходной схемы. Проверка образца не подтверждает соответствие произвольного проекта ЕСКД.

### Редакции стандартов

На 30 декабря 2026 года для этого листа выбраны действующие в России редакции. В реестре Росстандарта можно сверить [основные надписи](https://protect.gost.ru/gost/details/69d422a2-3c0e-4561-a521-0c99f9cf4417), [форматы](https://protect.gost.ru/gost/details/aa681f87-ff49-4115-ad25-169e15d2af06), [линии](https://protect.gost.ru/gost/details/09645eb7-ee23-467a-a319-25b3112a7227), [шрифты](https://protect.gost.ru/gost/details/2acb3258-c28c-4e4a-b7ac-208043f2d95e) и [общие требования к схемам](https://protect.gost.ru/gost/details/87f1f382-a055-48b7-ae80-f359ff5e1f4e).

Для [ГОСТ Р 2.301-2026](https://protect.gost.ru/gost/details/ca4c6e2d-fcde-4d46-b851-b0cbd10a7e53), [2.303-2026](https://protect.gost.ru/gost/details/74a6410b-9422-4c9c-b9ee-2798a92f2d6a) и [2.304-2026](https://protect.gost.ru/gost/details/f744cc7d-56c7-4930-98c0-afeedd135827) дата введения — 1 октября 2027 года с правом досрочного применения.

[number]: https://normadocs.ru/gost_r_2.201-2023
[size]: https://normadocs.ru/gost_2.301-68
[form]: https://normadocs.ru/gost_r_2.104-2023
[list]: https://normadocs.ru/gost_2.701-2008
[font]: https://normadocs.ru/gost_2.304-81

## Rebuild / Повторная генерация

Run from the repository root with the [test dependencies](../verification/README.md). Команды перезаписывают учебные файлы в этой папке.

```sh
go build -buildvcs=false -trimpath -o ./splan2dxf .
python examples/make_demo.py ./splan2dxf
python examples/make_indicator.py ./splan2dxf
python site/build.py
python verification/indicator.py --refresh
python site/build.py
node site/smoke.mjs
```
