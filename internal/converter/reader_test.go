package converter

import (
	"bytes"
	"compress/zlib"
	"encoding/binary"
	"math"
	"reflect"
	"strings"
	"testing"
	"unicode/utf16"
)

// Синтетические примеры формата. Внешние файлы и установленный sPlan не нужны.
func fixtureJoin(b ...[]byte) []byte { return bytes.Join(b, nil) }

func fixtureInt(n int) []byte {
	b := make([]byte, 4)
	binary.LittleEndian.PutUint32(b, uint32(n))
	return b
}

func fixtureText(s string) []byte {
	units := utf16.Encode([]rune(s))
	b := make([]byte, 4+2*len(units))
	binary.LittleEndian.PutUint32(b, uint32(len(units)))
	for i, c := range units {
		binary.LittleEndian.PutUint16(b[4+i*2:], c)
	}
	return b
}

func fixtureFloats(v ...float32) []byte {
	b := make([]byte, len(v)*4)
	for i, f := range v {
		binary.LittleEndian.PutUint32(b[i*4:], math.Float32bits(f))
	}
	return b
}

func fixtureFile(pages ...[]byte) []byte {
	return fixtureJoin([]byte("\x07SPLAN80"), make([]byte, 9), fixtureText("Образец"),
		fixtureText(""), fixtureInt(0), fixtureInt(len(pages)-1), fixtureJoin(pages...))
}

func fixtureSheet(name string, footer int, records ...[]byte) []byte {
	return fixtureJoin(fixtureText(name), fixtureInt(210), fixtureInt(297), fixtureInt(10),
		make([]byte, 12), fixtureInt(len(records)-1), fixtureJoin(records...),
		bytes.Repeat([]byte{255}, 8), make([]byte, footer-8))
}

func fixtureHeader(kind byte) []byte {
	return fixtureJoin([]byte{kind, 0, 1}, fixtureInt(2), fixtureInt(0x563412), fixtureInt(0),
		fixtureInt(0xffffff), make([]byte, 5))
}

func fixtureBox() []byte  { return fixtureFloats(100, 100, 300, 100, 300, 150, 100, 150) }
func fixtureFont() []byte { return fixtureJoin(fixtureInt(5), []byte("\x05Arial")) }

func fixtureLabel(kind byte, text string) []byte {
	return fixtureJoin(fixtureHeader(kind), fixtureBox(), fixtureText(text), fixtureFont(),
		make([]byte, 5), fixtureInt(50), make([]byte, 5), fixtureText("example.invalid"), make([]byte, 38))
}

func fixtureLine() []byte {
	tail := make([]byte, 21)
	tail[5], tail[6] = 5, 3
	return fixtureJoin(fixtureHeader(4), fixtureInt(1), fixtureFloats(-4.5, 25, 1030, 1070), tail)
}

func fixturePart() []byte {
	group := fixtureJoin([]byte{6}, fixtureInt(1), fixtureLine(), fixtureLabel(11, ""), fixtureText("A1"))
	return fixtureJoin([]byte{7}, fixtureInt(0), group,
		fixtureLabel(3, "<ID>")[1:], fixtureText("K8"), fixtureLabel(3, "24 В")[1:],
		[]byte{1, 0, 0, 1}, fixtureText("Реле\rRelay"), fixtureText("K"), fixtureInt(8),
		make([]byte, 13), fixtureText("Модель"), make([]byte, 12+10))
}

func fixturePixel() []byte {
	bmp := make([]byte, 58)
	copy(bmp, "BM")
	for k, v := range map[int]uint32{2: 58, 10: 54, 14: 40, 18: 1, 22: 1, 34: 4} {
		binary.LittleEndian.PutUint32(bmp[k:], v)
	}
	bmp[26], bmp[28] = 1, 24
	copy(bmp[54:], []byte{17, 85, 153, 0})
	return bmp
}

func fixtureZlib(t *testing.T, b []byte) []byte {
	t.Helper()
	var buf bytes.Buffer
	z := zlib.NewWriter(&buf)
	if _, err := z.Write(b); err != nil {
		t.Fatal(err)
	}
	if err := z.Close(); err != nil {
		t.Fatal(err)
	}
	return buf.Bytes()
}

func fixtureParse(t *testing.T, data []byte) []Sheet {
	t.Helper()
	pages, err := parseSPL(data)
	if err != nil {
		t.Fatal(err)
	}
	return pages
}

func fixtureReject(t *testing.T, data []byte) {
	t.Helper()
	got, err := parseSPL(data)
	if err == nil || got != nil || !strings.Contains(err.Error(), "0x") {
		t.Fatalf("expected failure with offset and no partial drawing, got %d sheets, err %v", len(got), err)
	}
}

func TestSPLGeometry(t *testing.T) {
	line := fixtureLine()
	rectangle := fixtureJoin(fixtureHeader(2), fixtureBox(), fixtureFloats(100, 100), make([]byte, 31))
	polygon := fixtureJoin(fixtureHeader(5), fixtureInt(2), fixtureFloats(100, 100, 300, 100, 300, 150), make([]byte, 27))
	circle := fixtureJoin(fixtureHeader(1), fixtureInt(3), fixtureFloats(20, 0, 0, 20, -20, 0, 0, -20), make([]byte, 47))
	junction := fixtureJoin(fixtureHeader(8), fixtureFloats(20, 0))
	curve := fixtureJoin(fixtureHeader(12), fixtureInt(3), fixtureBox(), make([]byte, 21))
	raw := fixtureFile(fixtureSheet("А", 102, line, rectangle, polygon, circle, junction, curve))
	s := fixtureParse(t, raw)[0]
	if s.W != 297 || s.H != 210 || s.Name != "А" || s.Footer != 102 || len(s.Items) != 6 {
		t.Fatalf("unexpected sheet: %+v", s)
	}
	for i, want := range [][3]int{{4, 2, 21}, {2, 5, 31}, {5, 3, 27}, {1, 4, 47}, {8, 1, 0}, {12, 4, 21}} {
		o := s.Items[i]
		if got := [3]int{o.Kind, len(o.Points), len(o.Tail)}; got != want {
			t.Fatalf("item %d: got %v want %v", i, got, want)
		}
		if !bytes.Equal(raw[o.Pos:o.Pos+24], o.Raw) {
			t.Fatal("incorrect raw record offset")
		}
	}
	l := s.Items[0]
	if l.Points[0] != (Point{-4.5, 25}) || l.Points[1] != (Point{1030, 1070}) ||
		i32(l.Raw, 7) != 0x563412 || l.Tail[5] != 5 || l.Tail[6] != 3 {
		t.Fatalf("incorrect line: %+v", l)
	}
}

func TestSPLSheets(t *testing.T) {
	for _, sizes := range [][2]int{{102, 104}, {104, 102}, {102, 102}, {104, 104}} {
		file := fixtureFile(fixtureSheet("А", sizes[0], fixtureLine()), fixtureSheet("Б", sizes[1]))
		ss := fixtureParse(t, file)
		if len(ss) != 2 || ss[0].Name != "А" || ss[1].Name != "Б" ||
			ss[0].Footer != sizes[0] || ss[1].Footer != sizes[1] ||
			len(ss[0].Items) != 1 || len(ss[1].Items) != 0 {
			t.Fatalf("incorrect sheets for %v: %+v", sizes, ss)
		}
	}
}

func TestSPLText(t *testing.T) {
	title := "Цепь № 3 — ΔU < 5 мВ 🔧"
	dynamic := fixtureJoin(fixtureLabel(3, "Лист <PAGENO>"), fixtureText("Лист 2"))
	multiline := fixtureJoin(fixtureHeader(10), fixtureBox(), []byte{1}, fixtureFont(),
		make([]byte, 5), fixtureInt(29), fixtureInt(3), fixtureText("Л"), fixtureText(""), fixtureText("П"), make([]byte, 7))
	file := fixtureFile(fixtureSheet("Лист", 102, fixtureLabel(3, title), dynamic, multiline))
	items := fixtureParse(t, file)[0].Items
	if items[0].Lines[0] != title || items[0].Font != "Arial" || items[1].Lines[0] != "Лист 2" {
		t.Fatal("UTF-16 or dynamic text was not decoded correctly")
	}
	m := items[2]
	if !reflect.DeepEqual(m.Lines, []string{"Л", "", "П"}) || m.Align != 1 || i32(m.Attr, 5) != 29 {
		t.Fatalf("incorrect text box: %+v", m)
	}
}

func TestSPLComponent(t *testing.T) {
	raw := fixtureFile(fixtureSheet("Тест", 102, fixturePart(), fixtureLine()))
	items := fixtureParse(t, raw)[0].Items
	o := items[0]
	if len(items) != 2 || o.Title != "K8" || len(o.Kids) != 3 || items[1].Kind != 4 {
		t.Fatal("bad component structure")
	}
	g, tag, val := o.Kids[0], o.Kids[1], o.Kids[2]
	if g.Kind != 6 || len(g.Kids) != 2 || g.Kids[1].Lines[0] != "A1" {
		t.Fatal("incorrect group or contact")
	}
	if tag.Kind != -1 || tag.Hidden || tag.Lines[0] != "K8" || val.Kind != -2 || !val.Hidden || val.Lines[0] != "24 В" {
		t.Fatal("incorrect designation, value or visibility")
	}
	if !bytes.Equal(raw[tag.Pos:tag.Pos+23], tag.Raw[1:]) || len(tag.Raw) != 24 {
		t.Fatal("incorrect implicit text header")
	}
}

func TestSPLBitmap(t *testing.T) {
	mk := func(stream []byte) []byte {
		img := fixtureJoin(fixtureHeader(9), fixtureBox(), stream, make([]byte, 4))
		return fixtureFile(fixtureSheet("BMP", 102, img, fixtureLine()))
	}
	bmp := fixturePixel()
	zipped := fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp))
	items := fixtureParse(t, mk(zipped))[0].Items
	if len(items) != 2 || items[1].Kind != 4 || !bytes.Equal(items[0].Bitmap, bmp) {
		t.Fatal("image bytes or next record corrupted")
	}
	zipped[len(zipped)-1] ^= 1
	fixtureReject(t, mk(zipped))
	fixtureReject(t, mk([]byte("bad stream")))
	for _, n := range []int{-1, len(bmp) - 1, len(bmp) + 1, splMaxBitmap + 1} {
		fixtureReject(t, mk(fixtureZlib(t, fixtureJoin(fixtureInt(n), bmp))))
	}
	bmp[18] = 0
	fixtureReject(t, mk(fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp))))
}

func TestSPLMalformed(t *testing.T) {
	mk := func(obj []byte) []byte { return fixtureFile(fixtureSheet("Х", 102, obj)) }
	badCoords := fixtureLine()
	copy(badCoords[28:], fixtureFloats(float32(math.NaN())))
	badAngle := fixtureJoin(fixtureHeader(1), fixtureInt(3), fixtureBox(), fixtureFloats(float32(math.Inf(1))), make([]byte, 43))
	badWord := fixtureJoin(fixtureHeader(3), fixtureBox(), fixtureInt(1), []byte{0, 0xd8})
	badFont := fixtureJoin(fixtureHeader(3), fixtureBox(), fixtureText("ABC"), fixtureInt(4), []byte("\x05Arial"))
	nested := fixtureLine()
	for i := 0; i < splMaxDepth+1; i++ {
		nested = fixtureJoin([]byte{6}, fixtureInt(0), nested)
	}
	for name, data := range map[string][]byte{
		"signature":        []byte("not a drawing"),
		"no sheets":        fixtureFile(),
		"unsupported item": mk([]byte{127}),
		"negative points":  mk(fixtureJoin(fixtureHeader(4), fixtureInt(-2))),
		"extra points":     mk(fixtureJoin(fixtureHeader(4), fixtureInt(math.MaxInt32))),
		"group size":       mk(fixtureJoin([]byte{6}, fixtureInt(999999))),
		"UTF-16":           mk(badWord),
		"font":             mk(badFont),
		"NaN":              mk(badCoords),
		"infinite angle":   mk(badAngle),
		"depth":            mk(nested),
		"footer":           fixtureFile(fixtureSheet("А", 105, fixtureLine())),
		"second sheet":     fixtureFile(fixtureSheet("А", 102, fixtureLine()), fixtureSheet("Б", 104, []byte{127})),
	} {
		t.Run(name, func(t *testing.T) { fixtureReject(t, data) })
	}
}

func TestSPLAllTruncations(t *testing.T) {
	file := fixtureFile(fixtureSheet("Проверка", 102, fixturePart(), fixtureLine()))
	for n := 0; n < len(file); n++ {
		fixtureReject(t, file[:n])
	}
}

func FuzzSPLReader(f *testing.F) {
	f.Add(fixtureFile(fixtureSheet("Лист", 102, fixtureLine())))
	f.Add(fixtureFile(fixtureSheet("А", 104, fixturePart()), fixtureSheet("Б", 102)))
	f.Fuzz(func(t *testing.T, b []byte) {
		sheets, err := parseSPL(b)
		if err != nil && sheets != nil {
			t.Fatalf("partial data on error: %v", err)
		}
		if err == nil && len(sheets) == 0 {
			t.Fatal("no sheet in accepted file")
		}
	})
}

func TestLiteralLabelsAndResolvedFields(t *testing.T) {
	for _, literal := range []string{"x < y > z", "1<2; 5>3", "БЛОК<1>", "Q1 из <ОУ>"} {
		for _, next := range [][]byte{nil, fixtureLine(), fixturePart(), fixtureJoin([]byte{6}, fixtureInt(0), fixtureLine())} {
			records := [][]byte{fixtureLabel(3, literal)}
			if next != nil {
				records = append(records, next)
			}
			ss := fixtureParse(t, fixtureFile(fixtureSheet("A", 104, records...)))
			if len(ss[0].Items) != len(records) || ss[0].Items[0].Lines[0] != literal {
				t.Fatal("lost literal", literal)
			}
		}
	}
	resolved := fixtureJoin(fixtureLabel(3, "<CUSTOM>"), fixtureText("U1"))
	ss := fixtureParse(t, fixtureFile(fixtureSheet("A", 102, resolved, fixtureLine())))
	if ss[0].Items[0].Lines[0] != "U1" || ss[0].Items[1].Kind != 4 {
		t.Fatal("lost resolved label or next line")
	}
}
