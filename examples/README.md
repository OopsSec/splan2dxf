# LED indicator · Светодиодный индикатор

![5 V LED indicator with switch S1 and resistor R1](demo.svg)

## English

Download [demo.spl8](demo.spl8) and drop it onto the converter. Compare your output with [demo.dxf](demo.dxf). Try editing **330 Ω** or moving resistor **R1** together with its labels in a CAD editor. The 160 × 80 mm sheet contains 26 entities, including 8 editable text labels. Measure the centre-to-centre distance between the +5 В and GND terminals in model space. It should be **34 mm**.

This synthetic input is for testing the converter. Opening it in sPlan has not been verified. The [SVG preview](demo.svg) uses the DXF geometry and adds a dotted background. Fonts can vary by viewer.

## Русский

Скачайте [demo.spl8](demo.spl8) и перетащите его на конвертер. Сравните результат с [demo.dxf](demo.dxf). Попробуйте изменить надпись **330 Ω** или переместить резистор **R1** вместе с подписями в САПР. На листе 160 × 80 мм размещено 26 объектов, включая 8 редактируемых надписей. В модели между центрами клемм +5 В и GND должно быть **34 мм**.

Этот файл создан программно для проверки конвертера. Открытие в sPlan не проверялось. Для [превью SVG](demo.svg) использована геометрия DXF и добавлена точечная сетка. Вид шрифтов зависит от программы просмотра.

## Rebuild · Повторная генерация

Run from the repository root to replace the three demo files.
Запустите из корня репозитория, чтобы перезаписать три файла примера.

```sh
python -m pip install -r verification/requirements.txt
go build -o splan2dxf .
python examples/make_demo.py ./splan2dxf
```
