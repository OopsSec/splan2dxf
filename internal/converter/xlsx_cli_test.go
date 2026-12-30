//go:build !js

package converter

import (
	"archive/zip"
	"bytes"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func readCLIWorksheet(t *testing.T, path string) string {
	t.Helper()
	z, err := zip.OpenReader(path)
	if err != nil {
		t.Fatal(err)
	}
	defer z.Close()
	data, err := fs.ReadFile(&z.Reader, "xl/worksheets/sheet1.xml")
	if err != nil {
		t.Fatal(err)
	}
	return string(data)
}

func TestXLSXCLISelectionAndCollisions(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "Схема.spl8")
	data := fixtureFile(
		fixtureSheet("FIRST", 102, fixturePart()),
		fixtureSheet("SECOND", 102, fixturePart()),
		fixtureSheet("THIRD", 102, fixturePart()))
	if err := os.WriteFile(path, data, 0600); err != nil {
		t.Fatal(err)
	}
	existing := filepath.Join(dir, "Схема_parts.xlsx")
	if err := os.WriteFile(existing, []byte("keep"), 0600); err != nil {
		t.Fatal(err)
	}
	var out, diag bytes.Buffer
	args := []string{"--quiet", "--lang", "ru", "--xlsx", "--sheets", "3,1", path}
	if code := runWithStreams(args, &out, &diag); code != 0 || diag.Len() != 0 {
		t.Fatalf("status %d: %s", code, &diag)
	}
	name := "Схема_parts (2).xlsx"
	if !strings.Contains(out.String(), name) || !strings.Contains(out.String(), "Строк с компонентами: 2") || strings.Contains(out.String(), "Масштаб") {
		t.Fatalf("unexpected result: %s", &out)
	}
	sheet := readCLIWorksheet(t, filepath.Join(dir, name))
	if !strings.Contains(sheet, "Обозначение") || strings.Contains(sheet, "SECOND") ||
		strings.Index(sheet, "THIRD") < 0 || strings.Index(sheet, "THIRD") >= strings.Index(sheet, "FIRST") {
		t.Fatal("wrong sheet order, selection or language")
	}
	if b, err := os.ReadFile(existing); err != nil || string(b) != "keep" {
		t.Fatalf("existing file changed: %q %v", b, err)
	}
	if entries, err := os.ReadDir(dir); err != nil || len(entries) != 3 {
		t.Fatalf("unexpected additional output: %v %v", entries, err)
	}
}

func TestXLSXCLIBatch(t *testing.T) {
	dir := t.TempDir()
	outDir := filepath.Join(dir, "out")
	for name, data := range map[string][]byte{
		"A.spl7": project7(page7("First", part7()), page7("Legacy \xc2", part7())),
		"B.spl8": fixtureFile(fixtureSheet("First", 102, fixturePart()), fixtureSheet("Empty", 102, fixtureLabel(3, "R3"))),
		"C.spl8": fixtureFile(fixtureSheet("First", 102, fixturePart()), fixtureSheet("Last", 102, fixturePart(), fixturePart())),
	} {
		if err := os.WriteFile(filepath.Join(dir, name), data, 0600); err != nil {
			t.Fatal(err)
		}
	}
	var diag bytes.Buffer
	args := []string{"--quiet", "--lang=en", "--encoding=1251", "--xlsx", "--sheets=2", "-o", outDir, dir}
	if code := runWithStreams(args, io.Discard, &diag); code != 1 {
		t.Fatalf("expected partial failure: %d %s", code, &diag)
	}
	for _, want := range []string{"XLSX files saved: 2", "Component rows: 3", "Windows-1251", "B.spl8", "No components"} {
		if !strings.Contains(diag.String(), want) {
			t.Fatalf("missing %q in batch output: %s", want, &diag)
		}
	}
	if entries, err := os.ReadDir(outDir); err != nil || len(entries) != 2 {
		t.Fatalf("unexpected output: %v %v", entries, err)
	}
	for name, marker := range map[string]string{"A_parts.xlsx": "Legacy В", "C_parts.xlsx": "Last"} {
		sheet := readCLIWorksheet(t, filepath.Join(outDir, name))
		if !strings.Contains(sheet, "Reference") || !strings.Contains(sheet, marker) || strings.Contains(sheet, "First") {
			t.Fatalf("%s: wrong encoding, language or sheet", name)
		}
	}
}

func TestXLSXCLIValidation(t *testing.T) {
	dir := t.TempDir()
	dest := filepath.Join(dir, "out")
	path := filepath.Join(dir, "A.spl8")
	data := fixtureFile(fixtureSheet("No components", 102, fixtureLine()),
		fixtureSheet(strings.Repeat("A", 32768), 102, fixturePart()))
	if err := os.WriteFile(path, data, 0600); err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct {
		option, want string
		code         int
	}{
		{"--zip", "--zip", 2},
		{"--librecad", "--librecad", 2},
		{"--sheets=", "--sheets", 2},
		{"--sheets=3", "Нет листа 3", 1},
		{"--sheets=1", "нет компонентов", 1},
		{"--sheets=2", "32 767", 1},
	} {
		var diag bytes.Buffer
		args := []string{"--quiet", "--lang=ru", "--xlsx", "-o", dest, tc.option, path}
		if code := runWithStreams(args, io.Discard, &diag); code != tc.code || !strings.Contains(diag.String(), tc.want) {
			t.Fatalf("%s: %d %s", tc.option, code, &diag)
		}
		if _, err := os.Stat(dest); !os.IsNotExist(err) {
			t.Fatalf("%s: invalid input touched output directory", tc.option)
		}
	}
	for _, lang := range []string{"en", "ru"} {
		var out bytes.Buffer
		code := runWithStreams([]string{"--quiet", "--lang=" + lang, "--help"}, &out, io.Discard)
		if code != 0 || !strings.Contains(out.String(), "--xlsx") || !strings.Contains(out.String(), "_parts.xlsx") {
			t.Fatalf("missing XLSX in %s help", lang)
		}
	}
}

func TestXLSXCLIStemLimit(t *testing.T) {
	root := t.TempDir()
	stem := strings.Repeat("x", 250)
	for i, suffix := range []string{"_parts.xlsx", "_parts (2).xlsx"} {
		names, _, err := english.names(root, stem, ".xlsx", 1, 1)
		want := stem[:255-len(suffix)] + suffix
		if err != nil || len(names) != 1 || filepath.Base(names[0]) != want {
			t.Fatalf("trial %d: %v %v", i+1, names, err)
		}
		if err := os.WriteFile(names[0], nil, 0600); err != nil {
			t.Fatal(err)
		}
	}
}
