package converter

import (
	"errors"
	"reflect"
	"strings"
	"testing"
)

func TestComponentTablesOrder(t *testing.T) {
	sheets := []Sheet{
		{Name: "A", Items: []*Item{workbookPart("R1", "1k")}},
		{Name: "B", Items: []*Item{workbookPart("PRIVATE", "PRIVATE")}},
		{Name: "A", Items: []*Item{
			workbookPart("R11", "1k"), workbookPart("C1", "1k"), workbookPart("R2", "1k"),
			workbookPart("R3", "1K"), workbookPart("R4", "1k "), workbookPart("r5", "1k"),
			{Kind: 6, Kids: []*Item{workbookPart("R06", "1k"), workbookPart("КМ1", "+5 В")}},
			workbookPart("КМ2", "+5 В"),
		}},
	}
	detail, summary, err := componentTables(sheets, []int{2, 0}, "ru", nil)
	if err != nil || len(detail) != 11 {
		t.Fatalf("rows=%d err=%v", len(detail), err)
	}
	want := [][]string{
		{"№ листа", "Префикс", "Значение", "Количество", "Обозначения", "Проверка"},
		{"3", "R", "1k", "3", "R11, R2, R06", ""},
		{"3", "C", "1k", "1", "C1", ""},
		{"3", "R", "1K", "1", "R3", ""},
		{"3", "R", "1k ", "1", "R4", ""},
		{"3", "r", "1k", "1", "r5", ""},
		{"3", "КМ", "+5 В", "2", "КМ1, КМ2", ""},
		{"1", "R", "1k", "1", "R1", ""},
	}
	data, err := encodePartsWorkbook(detail, summary, "ru")
	if err != nil {
		t.Fatal(err)
	}
	first, second := readTables(t, data, "Компоненты")
	if !reflect.DeepEqual(first, detail) || !reflect.DeepEqual(second, want) || !reflect.DeepEqual(summary, want) {
		t.Fatalf("summary %#v, workbook %#v", summary, second)
	}
}

func TestComponentTablesManualReview(t *testing.T) {
	hideID, hideVal := workbookPart("PRIVATE", "01/02"), workbookPart("R3", "PRIVATE")
	hideID.Kids[0].Hidden = true
	hideVal.Kids[1].Hidden = true
	parts := []*Item{
		workbookPart("R1", "330"), workbookPart(" r1 ", "470"), workbookPart("", "24 V"), hideID, hideVal,
		workbookPart("K4711.1", "24 V"), workbookPart("K4711.2", "24 V"),
		workbookPart("R4", "  "), workbookPart("R5", "=1+1"),
	}
	data, n, err := partsXLSX([]Sheet{{Items: parts}}, []int{0}, "en")
	if err != nil || n != len(parts) {
		t.Fatalf("rows=%d err=%v", n, err)
	}
	_, counts := readTables(t, data, "Components")
	want := [][]string{
		{"Sheet", "Prefix", "Value", "Quantity", "References", "Review"},
		{"1", "R", "330", "", "R1", "Duplicate reference"},
		{"1", "", "470", "", " r1 ", "Duplicate reference"},
		{"1", "", "24 V", "", "", "Missing reference"},
		{"1", "", "01/02", "", "", "Hidden fields"},
		{"1", "R", "", "", "R3", "Hidden fields"},
		{"1", "", "24 V", "", "K4711.1", "Check reference"},
		{"1", "", "24 V", "", "K4711.2", "Check reference"},
		{"1", "R", "  ", "", "R4", "Missing value"},
		{"1", "R", "=1+1", "", "R5", "Check value"},
	}
	if !reflect.DeepEqual(counts, want) {
		t.Fatalf("unexpected counts: %#v", counts)
	}
	for _, value := range []string{"DNP", "dnf", " DNI ", "N/A", "tbd", "TBC", "nC", "?", "10?", " - ", "<VALUE>", "5 <TBD>"} {
		if reason := valueReview(strings.TrimSpace(value), countsLanguage("de")); reason != "Wert prüfen" {
			t.Errorf("unexpected review of %q: %q", value, reason)
		}
	}
}

func TestComponentTablesSplitLongReferences(t *testing.T) {
	// The first pair exactly fills one Excel cell. The non-BMP letter
	// takes two UTF-16 code units in each reference.
	first := "𐐀" + strings.Repeat("1", 16380)
	second := "𐐀" + strings.Repeat("2", 16381)
	last := "𐐀3"
	items := []*Item{workbookPart(first, "0"), workbookPart(second, "0"), workbookPart(last, "0")}
	for i, item := range items {
		item.Kids[0].Pos = i + 1
	}
	var view partsView
	_, _, err := componentTables([]Sheet{{Items: items}}, []int{0}, "de", &view)
	// The two long labels would span many text nodes. They still occupy
	// their slots in the group, with no direct links to the drawing.
	if err != nil || !reflect.DeepEqual(view.targets, []listingTarget{{[]int{0, 0}, 0, 0}, {[]int{3}, 0, 0}}) {
		t.Fatalf("split misaligned source fields: %+v, %v", view.targets, err)
	}
	data, n, err := partsXLSX([]Sheet{{Items: items}}, []int{0}, "de")
	if err != nil || n != 3 {
		t.Fatalf("rows=%d err=%v", n, err)
	}
	_, counts := readTables(t, data, "Bauteile")
	if len(counts) != 3 || counts[1][4] != first+", "+second || counts[1][3] != "2" ||
		counts[2][4] != last || counts[2][3] != "1" {
		t.Fatal("split changed or lost a reference")
	}
}

func TestPartsViewBeforePreview(t *testing.T) {
	for _, tc := range []struct {
		ref string
		pos int
	}{
		{strings.Repeat("R", 125), 33},
		{strings.Repeat("R", 126), 33},
		{strings.Repeat("^", 63), 33},
		{strings.Repeat("П", 2048), 33},
		{strings.Repeat("П", 2049), 0},
		{"R1\rR2", 0},
		{"R1\x00", 0},
		{"R1\x1b", 0},
		{"R1\uffff", 0},
		{"R1\tR2", 33},
		{"\t ", 0},
	} {
		part := workbookPart(tc.ref, "47 Ω")
		part.Kids[0].Pos = 33
		var view partsView
		rows, counts, err := componentTables([]Sheet{{Items: []*Item{part}}}, []int{0}, "en", &view)
		if err != nil || !reflect.DeepEqual(view.targets, []listingTarget{{[]int{tc.pos}, 0, 0}}) {
			t.Fatalf("reference %q, targets=%+v, err=%v", tc.ref, view.targets, err)
		}
		if rows[1][2] != tc.ref || counts[1][4] != tc.ref {
			t.Fatalf("listing changed reference %q", tc.ref)
		}
	}
}

func TestComponentTablesIndependentBudgets(t *testing.T) {
	// Shared plain text in the raw tables may be well below 16 MiB but
	// consume more after XML encoding. Each worksheet has its own cap.
	value := strings.Repeat("&", 30000)
	detail := [][]string{append(partsHeader("en"), "Review")}
	counts := [][]string{{"Sheet", "Prefix", "Value", "Quantity", "References", "Review"}}
	for i := 0; i < 60; i++ {
		detail = append(detail, []string{"1", "A", "R1", value, "", "", ""})
		counts = append(counts, []string{"1", "R", value, "1", "R1", ""})
	}
	if _, err := encodePartsWorkbook(detail, counts, "en"); err != nil {
		t.Fatalf("independent budgets combined: %v", err)
	}
	counts = append(counts, counts[1:]...)
	if data, err := encodePartsWorkbook(detail[:2], counts, "en"); !errors.Is(err, errPartsXLSXLimit) || data != nil {
		t.Fatalf("partial workbook %d bytes, error=%v", len(data), err)
	}
}

func TestAdditionalReviewReasons(t *testing.T) {
	hideID := workbookPart("PRIVATE", "")
	hideID.Kids[0].Hidden = true
	hideVal := workbookPart("R9", "PRIVATE")
	hideVal.Kids[1].Hidden = true
	parts := []*Item{
		workbookPart("R1", "1k"), workbookPart("R2", "1k"),
		workbookPart("0008", "DNP"), workbookPart("0008", "330"),
		workbookPart("0099", ""), hideID, hideVal, workbookPart("", ""),
	}
	var view partsView
	detail, summary, err := componentTables([]Sheet{{Items: parts}}, []int{0}, "en", &view)
	if err != nil {
		t.Fatal(err)
	}
	want := map[int][]string{
		2: {"Check reference", "Check value"},
		3: {"Check reference"},
		4: {"Missing value"},
		5: {"Missing value"},
		7: {"Missing value"},
	}
	if !reflect.DeepEqual(view.extra, want) {
		t.Fatalf("secondary warnings %v", view.extra)
	}
	if summary[2][5] != "Duplicate reference" || summary[4][5] != "Check reference" ||
		summary[5][5] != "Hidden fields" || summary[6][5] != "Hidden fields" || summary[7][5] != "Missing reference" {
		t.Fatalf("primary warnings %v", summary)
	}
	data, err := encodePartsWorkbook(detail, summary, "en")
	if err != nil {
		t.Fatal(err)
	}
	_, counts := readTables(t, data, "Components")
	if !reflect.DeepEqual(summary, counts) {
		t.Fatalf("worksheet changed: %v", counts)
	}
}

func TestPartsViewSourceFields(t *testing.T) {
	record := func(pos int, ref string) *Item {
		part := workbookPart(ref, "330 Ω")
		part.Kids[0].Pos = pos
		return part
	}
	hidden := record(32, "R2")
	hidden.Kids[0].Hidden = true
	sheets := []Sheet{
		{Items: []*Item{record(5, "R5")}},
		{Items: []*Item{record(12, "R1"), record(16, "R5"), record(20, "C1"), record(22, "R2"),
			record(26, " r5 "), record(28, "R5"), hidden, record(38, " "), record(44, "R1, R2")}},
	}
	var view partsView
	detail, counts, err := componentTables(sheets, []int{1, 0}, "en", &view)
	if err != nil {
		t.Fatal(err)
	}
	want := []listingTarget{
		{[]int{12, 22}, 0, 0}, {[]int{16}, 1, 2}, {[]int{20}, 0, 0}, {[]int{26}, 2, 2}, {[]int{28}, 3, 2},
		{[]int{0}, 0, 0}, {[]int{0}, 0, 0}, {[]int{44}, 0, 0}, {[]int{5}, 0, 0},
	}
	if !reflect.DeepEqual(view.targets, want) {
		t.Fatalf("targets = %+v", view.targets)
	}
	d, c, err := componentTables(sheets, []int{1, 0}, "en", nil)
	if err != nil || !reflect.DeepEqual(d, detail) || !reflect.DeepEqual(c, counts) {
		t.Fatalf("navigation changed workbook data: %v", err)
	}
}
