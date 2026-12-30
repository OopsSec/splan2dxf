package converter

import (
	"archive/zip"
	"bytes"
	"io"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

func TestSheetSelectionBounds(t *testing.T) {
	for text, want := range map[string][]int{
		" * ": nil, "2": {2}, "003,1-2": {3, 1, 2},
		" 6 – 4 , 1 — 2, 3-3 ": {6, 5, 4, 1, 2, 3},
	} {
		got, err := english.parseSheetSelection(text)
		if err != nil || !slices.Equal(got, want) {
			t.Errorf("%q: %v %v", text, got, err)
		}
	}
	all, err := english.parseSheetSelection("10000-1")
	if err != nil || len(all) != splMaxSheets || all[0] != splMaxSheets || all[splMaxSheets-1] != 1 {
		t.Fatalf("upper bound: %d %v", len(all), err)
	}
	for _, text := range []string{
		"", " ", "0", "0-3", "-2", "+1", "1e3", "1.5", "1 2", "1--2", "1-", "1,2,", "1,,2",
		"*,2", "10001", "65536", "1-999999999999999999999", "1,01", "3-1,2", "1-10000,1-10000",
		strings.Repeat(" ", 16*splMaxSheets) + "1",
	} {
		if got, err := english.parseSheetSelection(text); err == nil || got != nil {
			t.Errorf("accepted invalid list, length %d", len(text))
		}
	}
}

func TestSheetSelectionOrderAndImages(t *testing.T) {
	root := t.TempDir()
	src := filepath.Join(root, "Board.spl8")
	bmp := fixturePixel()
	image := fixtureJoin(fixtureHeader(9), fixtureBox(), fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp)), make([]byte, 4))
	raw := fixtureFile(
		fixtureSheet("A", 102, fixtureLabel(3, "FIRST")),
		fixtureSheet("B", 102, image),
		fixtureSheet("C", 102, fixtureLabel(3, "THIRD")))
	if err := os.WriteFile(src, raw, 0600); err != nil {
		t.Fatal(err)
	}
	// A collision on the second selected page must rename the entire set.
	existing := filepath.Join(root, "Board_001.dxf")
	if err := os.WriteFile(existing, []byte("previous"), 0600); err != nil {
		t.Fatal(err)
	}
	var out, diag bytes.Buffer
	if code := runWithStreams([]string{"--quiet", "--sheets", "3, 1", src}, &out, &diag); code != 0 {
		t.Fatalf("%d %s", code, diag.String())
	}
	first, third := "Board (2)_001.dxf", "Board (2)_003.dxf"
	if strings.Index(out.String(), third) < 0 || strings.Index(out.String(), third) >= strings.Index(out.String(), first) {
		t.Fatalf("wrong output order: %s", out.String())
	}
	for name, text := range map[string]string{first: "FIRST", third: "THIRD", "Board_001.dxf": "previous"} {
		b, err := os.ReadFile(filepath.Join(root, name))
		if err != nil || !bytes.Contains(b, []byte(text)) {
			t.Errorf("%s: wrong content, %v", name, err)
		}
	}
	if entries, err := os.ReadDir(root); err != nil || len(entries) != 4 {
		t.Fatalf("unexpected unselected page or BMP: %v %v", entries, err)
	}
	for i, test := range []struct {
		spec, name string
		files      []string
	}{
		{"3,1", "Board.zip", []string{"Sheet_003.dxf", "Sheet_001.dxf"}},
		{"2", "Board (2).zip", []string{"Sheet_002.dxf", ".bmp"}},
		{"3-1", "Board (3).zip", []string{"Sheet_003.dxf", "Sheet_002.dxf", "Sheet_001.dxf", ".bmp"}},
	} {
		if code := runWithStreams([]string{"--quiet", "--zip", "--sheets=" + test.spec, src}, io.Discard, &diag); code != 0 {
			t.Fatalf("%d %s", code, diag.String())
		}
		z, err := zip.OpenReader(filepath.Join(root, test.name))
		if err != nil {
			t.Fatal(err)
		}
		defer z.Close()
		if len(z.File) != len(test.files) {
			t.Fatalf("archive %d: got %d files", i, len(z.File))
		}
		for n, want := range test.files {
			if !strings.HasSuffix(z.File[n].Name, want) {
				t.Errorf("archive %d: got %s, expected %s", i, z.File[n].Name, want)
			}
		}
	}
}

func TestSheetSelectionBatch(t *testing.T) {
	root := t.TempDir()
	good := filepath.Join(root, "Legacy.spl7")
	short := filepath.Join(root, "Short.spl8")
	dest := filepath.Join(root, "out")
	if err := os.WriteFile(good, project7(page7("A", label7(3, "FIRST")), page7("B", label7(3, "5 \xc2"))), 0600); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(short, fixtureFile(fixtureSheet("A", 102, fixtureLine())), 0600); err != nil {
		t.Fatal(err)
	}
	for _, test := range []struct {
		args []string
		code int
		want string
	}{
		{[]string{"--lang=ru", "--sheets", "1,2", short}, 1, "Нет листа 2"},
		{[]string{"--lang=en", "--sheets", "1,2", "--zip", short}, 1, "Sheet 2 does not exist"},
		{[]string{"--lang=ru", "--sheets", "2-1,1", good}, 2, "Лист 1 указан"},
		{[]string{"--lang=en", "--sheets", "x", good}, 2, "Invalid --sheets"},
		{[]string{"--sheets=1", "--sheets=2", good}, 2, "--sheets"},
		{[]string{"--sheets", "--zip", good}, 2, "--sheets"},
		{[]string{good, "--sheets", "1"}, 2, "--sheets"},
	} {
		var diag bytes.Buffer
		code := runWithStreams(append([]string{"--quiet", "-o", dest}, test.args...), io.Discard, &diag)
		if code != test.code || !strings.Contains(diag.String(), test.want) {
			t.Errorf("%v: %d %s", test.args, code, diag.String())
		}
		if _, err := os.Stat(dest); !os.IsNotExist(err) {
			t.Fatal("invalid selection created an output directory")
		}
	}
	var diag bytes.Buffer
	args := []string{"--quiet", "--lang=ru", "--encoding=1251", "--librecad", "--sheets", "2", "-o", dest, short, good}
	if code := runWithStreams(args, io.Discard, &diag); code != 1 || !strings.Contains(diag.String(), "Нет листа 2") {
		t.Fatalf("batch: %d %s", code, diag.String())
	}
	if entries, err := os.ReadDir(dest); err != nil || len(entries) != 1 {
		t.Fatalf("%v %v", entries, err)
	}
	b, err := os.ReadFile(filepath.Join(dest, "Legacy_002.dxf"))
	if err != nil || !bytes.Contains(b, []byte("5 В")) || !bytes.Contains(b, []byte(libreStyle)) {
		t.Fatalf("incorrect legacy DXF: %v", err)
	}
}

func TestSheetSelectionSourceNumbers(t *testing.T) {
	names, _, err := english.names(t.TempDir(), "P", ".dxf", 10000, 1, 7, 1)
	if err != nil || len(names) != 2 || filepath.Base(names[0]) != "P_00007.dxf" || filepath.Base(names[1]) != "P_00001.dxf" {
		t.Fatalf("%v %v", names, err)
	}
	root := t.TempDir()
	src := filepath.Join(root, "Panel.spl8")
	raw := fixtureFile(
		fixtureSheet("A", 102, fixtureLine()),
		fixtureSheet("B", 102, fixtureLabel(3, "invalid\ntext")),
		fixtureSheet("C", 102, fixtureLine()))
	if err := os.WriteFile(src, raw, 0600); err != nil {
		t.Fatal(err)
	}
	for _, mode := range []exportMode{exportDXF, exportZIP} {
		dir := t.TempDir()
		_, err := english.exportEncoded(src, dir, mode, false, "auto", []int{2, 1})
		if err == nil || !strings.Contains(err.Error(), "Sheet 2") {
			t.Fatalf("wrong source sheet number: %v", err)
		}
		if entries, err := os.ReadDir(dir); err != nil || len(entries) != 0 {
			t.Fatalf("unexpected partial export: %v %v", entries, err)
		}
	}
	r, err := english.exportEncoded(src, root, exportDXF, false, "auto", []int{3})
	if err != nil || len(r.files) != 1 || filepath.Base(r.files[0]) != "Panel_003.dxf" {
		t.Fatalf("unselected DXF error affected sheet 3: %v %v", r.files, err)
	}
}
