"""A4 paper example. Coordinates in millimetres from the top left of the sheet."""
import argparse
import math
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from make_demo import HERE, document, group, mm, spl


def wire(*points, pen=4, arrow=False):
    return spl.line(*mm(*points), width=pen, end=2 if arrow else 0, size=1)


def label(text, x, y, span, height=3.5, angle=0):
    # Invert the converter's text cell metrics. Anchor at the centre of the capitals.
    cell = height / .52
    dx, dy = span / 2 + .06 * cell, .46 * cell
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    corners = [(x + u*c - v*s, y + u*s + v*c)
               for u, v in [(-dx, -dy), (dx, -dy), (dx, cell-dy), (-dx, cell-dy)]]
    return spl.label(text, mm(*corners), link="")


def branch(i, y):
    yield wire((55, y), (71, y))
    yield group(wire((71, y), (80, y-3*math.sqrt(3))),
                label(f"SA{i}", 75.5, y-12, 9))
    yield wire((80, y), (105, y))
    yield group(wire((105, y-2), (115, y-2), (115, y+2), (105, y+2), (105, y-2)),
                label(f"R{i}", 110, y-12, 6.2), label("330", 110, y+8, 8))
    yield wire((115, y), (144, y))
    yield group(wire((144, y-3), (150, y), (144, y+3), (144, y-3)),
                wire((150, y-3), (150, y+3)), wire((144, y), (150, y)),
                wire((146, y-4), (150, y-8), arrow=True),
                wire((149, y-4), (153, y-8), arrow=True),
                label(f"HL{i}", 147, y-12, 9))
    yield wire((150, y), (180, y))


def circuit():
    for i, y in enumerate((42, 144), 1):
        circle = [(36+1.5*math.cos(a*math.tau/32), y-1.5*math.sin(a*math.tau/32)) for a in range(32)]
        yield group(spl.oval(mm(*circle), (360, 10*y), width=4),
                    label(f"XT{i}", 36, y-8, 9), label(("+5 В", "0 В")[i-1], 36, y+8, 10))
    yield wire((37.5, 42), (55, 42), (55, 120))
    yield wire((37.5, 144), (180, 144), (180, 42))
    for i, y in enumerate((42, 81, 120), 1):
        yield from branch(i, y)
    for x, y in ((55, 42), (55, 81), (180, 81), (180, 120)):
        yield spl.head(8, mode=1, style=15, fill=0) + spl.points((10*x, 10*y))


def parts():
    for x in (40, 150, 160):
        yield wire((x, 162), (x, 225), pen=7)
    for y in (162, 177, 185, 193, 201, 209, 217, 225):
        yield wire((20, y), (205, y), pen=7 if y in (162, 177, 225) else 3)
    yield label("Поз.", 30, 166.5, 7.5, 2.5)
    yield label("обозначение", 30, 172, 17.5, 2.5)
    for s, x, w in (("Наименование", 95, 33), ("Кол.", 155, 7), ("Примечание", 182.5, 27)):
        yield label(s, x, 169.5, w, 3.5 if x != 155 else 2.5)
    rows = [("HL1", "Светодиод красный", 45, 1),
            ("HL2", "Светодиод жёлтый", 44, 1),
            ("HL3", "Светодиод зелёный", 46, 1),
            ("R1-R3", "Резистор 330 Ом", 39, 3),
            ("SA1-SA3", "Выключатель однополюсный", 65, 3),
            ("XT1, XT2", "Зажим винтовой", 38, 2)]
    for i, (ref, name, span, count) in enumerate(rows):
        y = 181 + 8*i
        yield label(ref, 30, y, (9, 9, 9, 11, 15, 16)[i], 3.5 if i < 3 else 2.5)
        yield label(name, 43+span/2, y, span)
        yield label(str(count), 155, y, 2.5)


def border():
    code = "УЧ.001 Э3"
    yield wire((20, 5), (205, 5), (205, 292), (20, 292), (20, 5), pen=7)
    yield wire((20, 19), (90, 19), (90, 5), pen=7)
    yield label(code, 55, 12, 34, 5, 180)
    for x in (8, 13):
        yield wire((x, 147), (x, 292), pen=3)
    for y in (147, 182, 207, 232, 267, 292):
        yield wire((8, y), (20, y), pen=3)
    for s, y in zip(("Подп. и дата", "Инв. № дубл.", "Взам. инв. №", "Подп. и дата", "Инв. № подл."),
                    (164.5, 194.5, 219.5, 249.5, 279.5)):
        yield label(s, 10.5, y, 20, 2.5, -90)
    for y in range(237, 292, 5):
        yield wire((20, y), (205 if y == 237 else 85, y), pen=7 if y in (237, 257, 262) else 3)
    for x in (27, 37, 60, 75, 85):
        yield wire((x, 237), (x, 262 if x == 27 else 292), pen=7)
    for s, x, span in (("Изм.", 23.5, 5.2), ("Лист", 32, 7), ("№ докум.", 48.5, 16),
                       ("Подп.", 67.5, 10), ("Дата", 80, 7.5)):
        yield label(s, x, 259.5, span, 2.5)
    for s, y, span in (("Разраб.", 264.5, 13), ("Пров.", 269.5, 9), ("Т. контр.", 274.5, 14),
                       ("Н. контр.", 284.5, 14), ("Утв.", 289.5, 7)):
        yield label(s, 21.5+span/2, y, span, 2.5)
    yield wire((195, 237), (195, 252), pen=7)
    yield wire((195, 242), (205, 242), pen=7)
    yield label("Вер.", 200, 239.5, 7, 2.5)
    yield label(code, 140, 244.5, 46, 7)
    for y in (252, 277):
        yield wire((85, y), (205, y), pen=7)
    yield wire((155, 252), (155, 292), pen=7)
    yield label("Блок индикации", 120, 257.5, 50, 5)
    yield label("Схема электрическая", 120, 265.5, 49)
    yield label("принципиальная", 120, 271.5, 38)
    for y in (257, 272):
        yield wire((155, y), (205, y), pen=7)
    for x in (160, 165, 170, 187):
        yield wire((x, 257 if x < 170 else 252), (x, 272), pen=3 if x < 170 else 7)
    yield wire((175, 272), (175, 277), pen=7)
    for s, x, span in (("Лит.", 162.5, 7), ("Масса", 178.5, 10), ("Масштаб", 196, 14)):
        yield label(s, x, 254.5, span, 2.5)
    yield label("Лист", 161, 274.5, 8, 2.5)
    yield label("Листов 1", 190, 274.5, 15, 2.5)
    yield label("Формат А4", 191, 9, 17, 2.5)


def drawing():
    frame = [item[:23] + b"\x01" + item[24:] for item in (*border(), *parts())]
    sheet = spl.page(*frame, *circuit(), width=210, height=297)
    body = bytearray(sheet[len(spl.text("Тест")):])
    struct.pack_into("<f", body, 20, .25)
    struct.pack_into("<di", body, len(body)-102+16, 1.0, 1)
    return document(spl.text("Индикатор") + body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("converter", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        source = Path(tmp, "indicator.spl8")
        source.write_bytes(drawing())
        subprocess.run([args.converter.resolve(), "--quiet", source], check=True)
        for path in (source, source.with_suffix(".dxf")):
            (HERE / path.name).write_bytes(path.read_bytes())
