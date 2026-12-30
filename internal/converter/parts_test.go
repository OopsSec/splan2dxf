package converter

import (
	"bytes"
	"encoding/csv"
	"errors"
	"reflect"
	"strings"
	"testing"
)

func readPartsCSV(t *testing.T, sheets []Sheet, indices []int, lang string, sep rune) [][]string {
	t.Helper()
	b, count, err := partsCSV(sheets, indices, lang)
	if err != nil || !bytes.HasPrefix(b, []byte("\xef\xbb\xbf")) || !bytes.HasSuffix(b, []byte("\r\n")) ||
		bytes.Contains(bytes.ReplaceAll(b, []byte("\r\n"), nil), []byte("\n")) {
		t.Fatalf("invalid CSV, %d bytes: %v", len(b), err)
	}
	reader := csv.NewReader(bytes.NewReader(b[3:]))
	reader.Comma = sep
	reader.FieldsPerRecord = 6
	rows, err := reader.ReadAll()
	if err != nil || len(rows) != count+1 {
		t.Fatalf("read %d rows for %d components: %v", len(rows), count, err)
	}
	return rows
}

func TestPartsCSVSelection(t *testing.T) {
	part := compatPart(fixtureLine(), fixtureJoin(fixtureLabel(3, "<ID>"), fixtureText("R1")), fixtureLabel(3, "2,2 kΩ"), [4]byte{1, 0, 1, 1}, "Resistor")
	sheets := fixtureParse(t, fixtureFile(
		fixtureSheet("Общий", 102, compatGroup(fixturePart(), part), part),
		fixtureSheet("План", 102, fixtureLabel(3, "C18"), compatGroup(fixtureLabel(3, "R2"))),
		fixtureSheet("Лист; \"Б\"", 104, part)))
	rows := readPartsCSV(t, sheets, []int{2, 0}, "ru", ';')
	want := [][]string{
		{"№ листа", "Имя листа", "Обозначение", "Значение", "Название", "Скрытые поля"},
		{"3", "Лист; \"Б\"", "R1", "2,2 kΩ", "", ""},
		{"1", "Общий", "K8", "", "", "Значение"},
		{"1", "Общий", "R1", "2,2 kΩ", "", ""},
		{"1", "Общий", "R1", "2,2 kΩ", "", ""},
	}
	if !reflect.DeepEqual(rows, want) {
		t.Fatalf("got %#v", rows)
	}
	for _, selection := range [][]int{nil, {1}} {
		if b, n, err := partsCSV(sheets, selection, "en"); b != nil || n != 0 || err != nil {
			t.Fatalf("invented components: %q %d %v", b, n, err)
		}
	}
	for _, selection := range [][]int{{0, -1}, {0, 3}} {
		if b, n, err := partsCSV(sheets, selection, "en"); b != nil || n != 0 || err == nil {
			t.Fatalf("partial result: %q %d %v", b, n, err)
		}
	}
}

func TestPartsCSVHidden(t *testing.T) {
	record := compatPart(fixtureLine(), fixtureJoin(fixtureLabel(3, "<ID>"), fixtureText("PRIVATE")), fixtureLabel(3, "PRIVATE"), [4]byte{}, "PRIVATE")
	fallback := compatPart(fixtureLine(), fixtureJoin(fixtureLabel(3, "<ID>"), fixtureText("")), fixtureLabel(3, "Ω"), [4]byte{0, 0, 1, 1}, "Relay\rRelais")
	sheets := fixtureParse(t, fixtureFile(fixtureSheet("A", 102, record, fallback, compatGroup(fallback))))
	sheets[0].Items[2].Hidden = true
	rows := readPartsCSV(t, sheets, []int{0}, "en", ',')
	want := [][]string{
		{"1", "A", "", "", "", "Reference, Value"},
		{"1", "A", "", "Ω", "Relay", ""},
		{"1", "A", "", "", "", "Reference, Value"},
	}
	if !reflect.DeepEqual(rows[1:], want) {
		t.Fatalf("got %#v", rows)
	}
	legacy := mustRead7(t, project7(page7("Teil", part7())))
	de := readPartsCSV(t, legacy, []int{0}, "de", ';')
	if !reflect.DeepEqual(de[1], []string{"1", "Teil", "K2", "", "", "Wert"}) {
		t.Fatalf("legacy CSV %#v", de)
	}
}

func TestPartsCSVCellText(t *testing.T) {
	sheets := fixtureParse(t, fixtureFile(fixtureSheet("\t=1+1", 102, fixturePart())))
	o := sheets[0].Items[0]
	tag, val := o.Kids[1], o.Kids[2]
	val.Hidden = false
	val.Lines[0] = "Ab\rX,Y\r\nZ\"K"
	for _, raw := range []string{"=1+1", "+2", "-3", "@name", "  =1", "\ufeff+42", "\u200b－5", "\tA", "\nB", "＝1", "＠2", "＋3"} {
		tag.Lines[0] = raw
		row := readPartsCSV(t, sheets, []int{0}, "en", ',')[1]
		if row[1] != "'\t=1+1" || row[2] != "'"+raw || row[3] != "Ab\nX,Y\nZ\"K" || tag.Lines[0] != raw {
			t.Fatalf("unexpected cell conversion: %#v", row)
		}
	}
}

func TestPartsCSVSize(t *testing.T) {
	sheets := fixtureParse(t, fixtureFile(fixtureSheet("A", 102, fixturePart())))
	write := func() ([]byte, int, error) { return partsCSV(sheets, []int{0}, "en") }
	id := sheets[0].Items[0].Kids[1]
	id.Lines[0] = "C"
	b, _, err := write()
	if err != nil {
		t.Fatal(err)
	}
	length := partsCSVLimit - len(b) + 1
	id.Lines[0] = strings.Repeat("C", length)
	if data, n, err := write(); err != nil || n != 1 || len(data) != partsCSVLimit {
		t.Fatalf("exact size: %d %d %v", len(data), n, err)
	}
	for _, value := range []string{id.Lines[0] + "C", strings.Repeat("\"", partsCSVLimit/2), strings.Repeat("C", partsCSVLimit+1)} {
		id.Lines[0] = value
		if data, n, err := write(); !errors.Is(err, errPartsCSVLimit) || n != 0 || data != nil {
			t.Fatalf("size cap: %d %d %v", len(data), n, err)
		}
	}
}
