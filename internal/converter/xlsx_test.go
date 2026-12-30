package converter

import (
	"archive/zip"
	"bytes"
	"encoding/xml"
	"errors"
	"io"
	"reflect"
	"strings"
	"testing"
)

func readWorkbook(t *testing.T, data []byte, name string) [][]string {
	t.Helper()
	detail, _ := readTables(t, data, name)
	return detail
}

func readTables(t *testing.T, data []byte, name string) ([][]string, [][]string) {
	t.Helper()
	zr, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		t.Fatal(err)
	}
	entries := map[string][]byte{}
	for _, f := range zr.File {
		r, err := f.Open()
		if err != nil {
			t.Fatal(err)
		}
		raw, err := io.ReadAll(r)
		r.Close()
		if err != nil {
			t.Fatal(err)
		}
		if err = xml.Unmarshal(raw, new(struct{})); err != nil {
			t.Fatalf("invalid XML in %s: %v", f.Name, err)
		}
		if bytes.Contains(raw, []byte("PRIVATE")) || bytes.Contains(raw, []byte(`TargetMode="External"`)) {
			t.Fatalf("unexpected hidden data or external link in %s", f.Name)
		}
		entries[f.Name] = raw
	}
	if len(entries) != 7 || !bytes.Contains(entries["xl/workbook.xml"], []byte(`sheet name="`+name+`"`)) {
		t.Fatal("unexpected package or worksheet name")
	}
	countName := map[string]string{"Components": "Counts", "Компоненты": "Количество", "Bauteile": "Anzahl"}[name]
	for _, needle := range []string{
		`<sheet name="` + countName + `" sheetId="2" r:id="rId3"/>`,
		`localSheetId="0">'` + name + `'!$1:$1`, `localSheetId="1">'` + countName + `'!$1:$1`,
	} {
		if !bytes.Contains(entries["xl/workbook.xml"], []byte(needle)) {
			t.Fatalf("missing sheet metadata: %s", needle)
		}
	}
	return readTable(t, entries["xl/worksheets/sheet1.xml"], 7), readTable(t, entries["xl/worksheets/sheet2.xml"], 6)
}

func readTable(t *testing.T, data []byte, width int) [][]string {
	t.Helper()
	var sheet struct {
		Rows []struct {
			Cells []struct {
				Type    string  `xml:"t,attr"`
				Text    string  `xml:"is>t"`
				Number  string  `xml:"v"`
				Formula *string `xml:"f"`
			} `xml:"c"`
		} `xml:"sheetData>row"`
		Dimension struct {
			Ref string `xml:"ref,attr"`
		} `xml:"dimension"`
		Filter struct {
			Ref string `xml:"ref,attr"`
		} `xml:"autoFilter"`
		Pane struct {
			State string `xml:"state,attr"`
		} `xml:"sheetViews>sheetView>pane"`
	}
	if err := xml.Unmarshal(data, &sheet); err != nil {
		t.Fatal(err)
	}
	if sheet.Dimension.Ref == "" || sheet.Filter.Ref != sheet.Dimension.Ref || sheet.Pane.State != "frozen" {
		t.Fatal("missing filter or frozen header")
	}
	var rows [][]string
	for i, row := range sheet.Rows {
		if len(row.Cells) != width {
			t.Fatalf("invalid row %d", i)
		}
		var values []string
		for j, c := range row.Cells {
			if c.Formula != nil {
				t.Fatal("formula written")
			}
			if i > 0 && (j == 0 || (width == 6 && j == 3 && row.Cells[5].Text == "")) {
				if c.Number == "" || c.Type != "" {
					t.Fatal("missing numeric sheet number or count")
				}
				values = append(values, c.Number)
			} else {
				if c.Number != "" || (c.Type != "inlineStr" && c.Text != "") {
					t.Fatal("invalid text cell")
				}
				values = append(values, c.Text)
			}
		}
		rows = append(rows, values)
	}
	return rows
}

func workbookPart(ref, value string) *Item {
	return &Item{Kind: 7, Kids: []*Item{{Kind: -1, Lines: []string{ref}}, {Kind: -2, Lines: []string{value}}}}
}

func TestPartsXLSXSelection(t *testing.T) {
	protected := workbookPart("PRIVATE", "PRIVATE")
	protected.Title = "PRIVATE"
	hiddenRef := workbookPart("PRIVATE", "10 мкФ")
	hiddenRef.Title = "PRIVATE"
	hiddenRef.Kids[0].Hidden = true
	blank := workbookPart("", "+5")
	blank.Title = "Контакт"
	sheets := []Sheet{
		{Name: "B", Items: []*Item{workbookPart("R1", "0123")}},
		{Name: "A", Items: []*Item{{Kind: 3, Lines: []string{"PRIVATE"}}}},
		{Name: "B", Items: []*Item{
			{Kind: 6, Kids: []*Item{workbookPart(" r1 ", "=1+1"), blank}},
			workbookPart("R1", "3/4"),
			{Kind: 6, Hidden: true, Kids: []*Item{protected}},
			hiddenRef,
			workbookPart("  ", "-5"),
		}},
	}
	data, n, err := partsXLSX(sheets, []int{2, 0}, "ru")
	if err != nil || n != 7 {
		t.Fatalf("exported %d components: %v", n, err)
	}
	got := readWorkbook(t, data, "Компоненты")
	want := [][]string{
		{"№ листа", "Имя листа", "Обозначение", "Значение", "Название", "Скрытые поля", "Проверка"},
		{"3", "B", " r1 ", "=1+1", "", "", "Повтор обозначения"},
		{"3", "B", "", "+5", "Контакт", "", "Нет обозначения"},
		{"3", "B", "R1", "3/4", "", "", "Повтор обозначения"},
		{"3", "B", "", "", "", "Обозначение, Значение", ""},
		{"3", "B", "", "10 мкФ", "", "Обозначение", ""},
		{"3", "B", "  ", "-5", "", "", "Нет обозначения"},
		{"1", "B", "R1", "0123", "", "", ""},
	}
	if !reflect.DeepEqual(got, want) {
		t.Fatalf("unexpected workbook %#v", got)
	}
	for _, sel := range [][]int{nil, {1}, {0, -1}, {0, 3}} {
		if b, n, err := partsXLSX(sheets, sel, "en"); b != nil || n != 0 || (err != nil) != (len(sel) > 1) {
			t.Fatalf("partial output for %v: %d, %v", sel, n, err)
		}
	}
	legacy := mustRead7(t, project7(page7("Teil", part7())))
	data, n, err = partsXLSX(legacy, []int{0}, "de")
	if err != nil || n != 1 {
		t.Fatalf("legacy: %d, %v", n, err)
	}
	if got := readWorkbook(t, data, "Bauteile"); got[0][6] != "Prüfung" || !reflect.DeepEqual(got[1], []string{"1", "Teil", "K2", "", "", "Wert", ""}) {
		t.Fatalf("bad legacy rows %#v", got)
	}
}

func TestPartsXLSXText(t *testing.T) {
	raw := "=A1+1 & <tag>\r\n _x0041_ _x005F_ \x01\tΩ \U0001f4a1"
	sheets := []Sheet{{Name: "03/08", Items: []*Item{workbookPart("0001", raw)}}}
	data, _, err := partsXLSX(sheets, []int{0}, "en")
	if err != nil {
		t.Fatal(err)
	}
	row := readWorkbook(t, data, "Components")[1]
	if row[1] != "03/08" || row[2] != "0001" || row[3] != "=A1+1 & <tag>\r\n _x005F_x0041_ _x005F_x005F_ _x0001_\tΩ \U0001f4a1" {
		t.Fatalf("unexpected text encoding %#v", row)
	}
}

func TestPartsXLSXLimits(t *testing.T) {
	many := func(count int, value string, want error) {
		t.Helper()
		items := make([]*Item, count)
		part := workbookPart("C", value)
		for i := range items {
			items[i] = part
		}
		data, n, err := partsXLSX([]Sheet{{Items: items}}, []int{0}, "en")
		if !errors.Is(err, want) || (want == nil && (n != count || len(data) == 0)) || (want != nil && (data != nil || n != 0)) {
			t.Fatalf("%d components: %d bytes, %d rows, err %v (want %v)", count, len(data), n, err, want)
		}
	}
	maxCell := strings.Repeat("\U0001f4a1", 16383) + "x"
	many(1, maxCell, nil)
	many(1, maxCell+"x", errPartsXLSXCell)
	many(20000, "", nil)
	many(20001, "", errPartsXLSXLimit)
	// After escaping, the XML alone exceeds 16 MiB despite compact input.
	many(103, strings.Repeat("&", 32767), errPartsXLSXLimit)
	many(513, strings.Repeat("A", 32767), errPartsXLSXLimit)
}
