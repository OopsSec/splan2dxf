# Indicator / Блок индикации

[English](#english) · [Русский](#русский) · [SPL8](indicator.spl8) · [DXF](indicator.dxf) · [SVG](indicator.svg) · [PDF](indicator.pdf)

<a href="indicator.pdf"><img src="indicator.svg" width="485" alt="Three indicator branches and a parts list / Схема блока индикации и перечень элементов"></a>

## English

[Open the drawing](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#a4). The A4 exercise has three switched LEDs, 11 groups and 66 editable labels. Hide `SP_FRAME` to isolate the circuit. Check **102 mm** between XT1 and XT2, then change R1 from 330 to 470 ohms. Update the parts list separately.

The layout follows selected ESKD drafting conventions for paper schematics. It uses Arial, an illustrative document number and blank approval fields. The generated SPL8 was checked with the independent QElectroTech reader. It has not been verified in the sPlan editor.

The smaller [test drawing](demo.spl8) checks colours, fills and groups. Compare [its DXF](demo.dxf) with [the illustration](demo.svg). The two terminals are **34 mm** apart. In the [three-sheet project](variants.spl8), search for 470 and print `1,3`. The PDF should contain the 330 and 680 ohm versions.

## Русский

[Открыть лист А4](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#a4). Отключите слой `SP_FRAME`, чтобы оставить только схему. Между центрами XT1 и XT2 должно быть **102 мм**. Измените номинал R1 с 330 на 470 Ом. В перечне вынесите R1 в отдельную строку, а в общей оставьте R2 и R3.

Лист рассчитан на учебную печать. В DXF 11 групп и 66 редактируемых надписей. Условный номер документа и незаполненные графы подписей оставлены для занятия. Использован Arial. Исходник проверен модулем чтения QElectroTech. Проверки в редакторе sPlan не было.

| Что проверять | Размеры и обозначения | Основание |
| --- | --- | --- |
| Лист и основная надпись | 210 × 297 мм, поля 20 мм слева и 5 мм с остальных сторон, форма 1 размером 185 × 55 мм | [ГОСТ Р 2.104-2023](https://normadocs.ru/gost_r_2.104-2023) |
| Перечень элементов | Графы 20, 110, 10 и 45 мм. Зазор над основной надписью 12 мм | [ГОСТ 2.701-2008, п. 5.7](https://normadocs.ru/gost_2.701-2008) |
| Электрическая принципиальная схема | Код Э3. Обозначения над элементами. Единицы DXF — миллиметры листа. Графа масштаба пустая | [ГОСТ 2.702-2011](https://normadocs.ru/gost_2.702-2011), [ГОСТ 2.710-81](https://normadocs.ru/gost_2.710-81) |
| R1–R3 | Резисторы 10 × 4 мм | [ГОСТ 2.728-74, таблица 6](https://normadocs.ru/gost_2.728-74) |
| HL1–HL3 | Светодиоды с двумя стрелками излучения | [ГОСТ 2.730-73, таблица 5](https://normadocs.ru/gost_2.730-73) |
| SA1–SA3, XT1 и XT2 | Замыкающие контакты и два отдельных зажима | [ГОСТ 2.755-87](https://normadocs.ru/gost_2.755-87) |

При выпуске электронной конструкторской документации перечень оформляют отдельно. Для рабочего проекта уточните обозначение, типы и параметры деталей, шрифт и реквизиты по требованиям организации. Конвертер не заменяет символы в ваших схемах.

[Цветной пример](demo.spl8) и [его DXF](demo.dxf) нужны для проверки заливок и групп. Здесь между клеммами **34 мм**. В [проекте из трёх листов](variants.spl8) найдите 470 и отправьте на печать `1,3`. В PDF останутся варианты на 330 и 680 Ом.

## Rebuild / Повторная генерация

Run from the repository root with the [test dependencies](../verification/README.md). Команды перезаписывают учебные файлы в этой папке.

```sh
go build -trimpath -o ./splan2dxf .
python examples/make_demo.py ./splan2dxf
python examples/make_indicator.py ./splan2dxf
python site/build.py
python verification/indicator.py --refresh
python site/build.py
node site/smoke.mjs
```
