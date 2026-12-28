# LED indicator · Светодиодный индикатор

![5 V LED indicator with switch S1 and resistor R1](demo.svg)

## English

Download [demo.spl8](demo.spl8) and drop it onto the converter. Compare your output with [demo.dxf](demo.dxf). Try editing **330 Ω** or moving resistor **R1** together with its labels in a CAD editor. The 160 × 80 mm sheet contains 26 entities, including 8 editable text labels. Measure the centre-to-centre distance between the +5 В and GND terminals in model space. It should be **34 mm**.

This synthetic input is for testing the converter. Both examples were opened in ABACOM sPlan 8.0 Viewer under Wine 10. The sPlan editor was not tested. The [SVG preview](demo.svg) uses the DXF geometry and adds a dotted background. Fonts can vary by viewer.

## Русский

Скачайте [demo.spl8](demo.spl8) и перетащите его на конвертер. Сравните результат с [demo.dxf](demo.dxf). Попробуйте изменить надпись **330 Ω** или переместить резистор **R1** вместе с подписями в САПР. На листе 160 × 80 мм размещено 26 объектов, включая 8 редактируемых надписей. В модели между центрами клемм +5 В и GND должно быть **34 мм**.

Этот файл создан программно для проверки конвертера. Оба примера открыты в ABACOM sPlan 8.0 Viewer под Wine 10. В редакторе sPlan файлы не проверялись. Для [превью SVG](demo.svg) использована геометрия DXF и добавлена точечная сетка. Вид шрифтов зависит от программы просмотра.

[Three sheets / Три листа](variants.spl8) · [Open in the viewer](https://aleksandrgapeev824.github.io/splan2dxf/spl8-viewer/#sheets) · [Открыть в браузере](https://aleksandrgapeev824.github.io/splan2dxf/ru/otkryt-spl8/#sheets)

The three variants use the same paper geometry and different R1 labels. Search for 470 to open the second sheet. Print `1,3` to get only the 330 Ω and 680 Ω versions.

Варианты отличаются номиналом R1 при одинаковой геометрии листа. По запросу 470 откроется второй лист. Введите `1,3` для печати вариантов 330 Ом и 680 Ом.

## Rebuild · Повторная генерация

Run from the repository root to replace the four demo files.
Запустите из корня репозитория, чтобы перезаписать четыре файла примера.

```sh
python -m pip install -r verification/requirements.txt
go build -o splan2dxf .
python examples/make_demo.py ./splan2dxf
```
