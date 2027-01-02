"""Generate a one-sheet SPLAN70 example for the viewer's encoding selector."""
import math
from struct import pack


def relay_sample() -> bytes:
    """S1 drives coil K1. Its normally open contact K1.1 switches lamp HL1."""
    ink, wire = 0x543519, 0xbc6411  # COLORREF

    def header(kind, color=ink, clear=1):
        return pack("<BBBiiiiiB", kind, 0, clear, 6, color, 0, color, 0, 0)

    def points(*xy):
        return b"".join(pack("<ff", x*10, y*10) for x, y in xy)

    def line(*xy, color=wire):
        return header(4, color) + pack("<i", len(xy)-1) + points(*xy) + bytes(11)

    def circle(x, y, r=1.5):
        angles = (i*math.tau/32 for i in range(32))
        loop = points(*((x+r*math.cos(a), y-r*math.sin(a)) for a in angles))
        return header(1) + pack("<i", 31) + loop + pack("<4f9x", x*10, y*10, 0, 0)

    def string(s):
        data = s.encode("cp1251")
        return pack("<iB", len(data), len(data)) + data

    def label(s, x, y, width, bold=False):
        a, b = x-width/2, x+width/2
        box = points((a, y-4), (b, y-4), (b, y+4), (a, y+4))
        return (header(3) + box + string(s) + string("Arial")
                + pack("<Bii5x", bold, ink, 80) + string("")*2)

    def group(*items):
        return b"\x06" + pack("<i", len(items)-1) + b"".join(items)

    def switch(y, ref, caption):
        return group(circle(44, y), circle(64, y),
                     line((45.35, y-.65), (62, y-9), color=ink),
                     label(ref, 54, y-16, 4*len(ref)+1, True),
                     label(caption, 54, y+12, 4*len(caption)))

    coil = group(header(2) + points((91, 20), (111, 20), (111, 30), (91, 30), (91, 20)) + bytes(9),
                 label("K1", 101, 9, 9, True), label("Катушка", 101, 37, 27))
    lamp = group(circle(101, 65, 7),
                 line((96.05, 60.05), (105.95, 69.95), color=ink),
                 line((96.05, 69.95), (105.95, 60.05), color=ink),
                 label("HL1", 101, 49, 13, True), label("Лампа", 101, 77, 21))
    items = [
        line((42.5, 25), (27, 25), (27, 65), (42.5, 65)),
        line((65.5, 25), (91, 25)), line((65.5, 65), (94, 65)),
        line((111, 25), (129, 25), (129, 65), (108, 65)),
        line((11.5, 45), (27, 45)), line((129, 45), (144.5, 45)),
        circle(10, 45), circle(146, 45),
        header(8, wire, 0) + points((27, 45)), header(8, wire, 0) + points((129, 45)),
        label("+12 В", 14, 37, 20, True), label("0 В", 142, 37, 12, True),
        switch(25, "S1", "Ключ"), coil, switch(65, "K1.1", "Контакт"), lamp,
    ]
    name = "Реле".encode("cp1251")
    project = b"\x07SPLAN70" + bytes(7) + b"\x00\x01" + bytes(8)
    sheet = pack("<B30sii2si12xi", len(name), name, 88, 156, b"\x05\x00", 10, len(items)-1)
    return project + sheet + b"".join(items) + b"\xff"*8 + bytes(24)
