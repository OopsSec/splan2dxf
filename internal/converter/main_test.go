package converter

import (
	"bytes"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func exampleSource(t *testing.T, dir string) string {
	t.Helper()
	name := filepath.Join(dir, "Устройство №2 (новое).SPL8")
	dat := fixtureFile(fixtureSheet("А", 102, fixtureLine(), fixtureLabel(3, "Ячейка ① · @W@  ")))
	if err := os.WriteFile(name, dat, 0600); err != nil {
		t.Fatal(err)
	}
	return name
}
func TestDropUnicodeAndRepeat(t *testing.T) {
	folder := t.TempDir()
	input := exampleSource(t, folder)
	original, _ := os.ReadFile(input)
	old := strings.TrimSuffix(input, ".SPL8") + ".dxf"
	if err := os.WriteFile(old, []byte("edited"), 0600); err != nil {
		t.Fatal(err)
	}
	for _, suffix := range []string{" (2).dxf", " (3).dxf"} {
		if rc := run([]string{"--quiet", input}); rc != 0 {
			t.Fatal(rc)
		}
		data, err := os.ReadFile(strings.TrimSuffix(input, ".SPL8") + suffix)
		if err != nil {
			t.Fatal(err)
		}
		for _, want := range []string{"Ячейка ① · @W@  \r\n", "AC1024\r\n", "\r\nSP_MARK\r\n", "\r\nEOF\r\n"} {
			if !bytes.Contains(data, []byte(want)) {
				t.Fatalf("missing %q", want)
			}
		}
	}
	before, _ := os.ReadFile(old)
	after, _ := os.ReadFile(input)
	if !bytes.Equal(before, []byte("edited")) || !bytes.Equal(original, after) {
		t.Fatal("input or existing result changed")
	}
}
func TestPublishNoReplace(t *testing.T) {
	dir := t.TempDir()
	a, b := filepath.Join(dir, "a"), filepath.Join(dir, "b")
	for _, name := range []string{a, b} {
		if err := os.WriteFile(name, []byte(name), 0600); err != nil {
			t.Fatal(err)
		}
	}
	if err := publish(a, b); err == nil {
		t.Fatal("overwrote existing target")
	}
	data, err := os.ReadFile(b)
	if err != nil || string(data) != b {
		t.Fatal("existing data changed")
	}
}
func TestBatchContinuesAndNoArtifacts(t *testing.T) {
	dir := t.TempDir()
	good := exampleSource(t, dir)
	bad := filepath.Join(dir, "Ошибка.spl8")
	dat := fixtureFile(fixtureSheet("A", 104, fixtureLine()), fixtureSheet("B", 102, fixtureLabel(3, "Поле\nс ошибкой")))
	if err := os.WriteFile(bad, dat, 0600); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "Отдельный каталог")
	if rc := run([]string{"--quiet", "-o", out, dir, good}); rc != 1 {
		t.Fatal(rc)
	}
	got, err := os.ReadDir(out)
	if err != nil || len(got) != 1 || !strings.HasPrefix(got[0].Name(), "Устройство") {
		t.Fatalf("unwanted files %v %v", got, err)
	}
}
func TestMultipleSheetsCollision(t *testing.T) {
	dir := t.TempDir()
	src := filepath.Join(dir, "A.spl8")
	dat := fixtureFile(fixtureSheet("one", 102, fixtureLine()), fixtureSheet("two", 104, fixtureLabel(3, "A")))
	if err := os.WriteFile(src, dat, 0600); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(dir, "A_002.dxf"), []byte("old"), 0600); err != nil {
		t.Fatal(err)
	}
	res, err := convert(src, "")
	if err != nil || len(res.files) != 2 {
		t.Fatal(res, err)
	}
	for i, s := range []string{"A (2)_001.dxf", "A (2)_002.dxf"} {
		if filepath.Base(res.files[i]) != s {
			t.Fatal(res)
		}
	}
}
func TestInstructionsAndReject(t *testing.T) {
	if run([]string{"--quiet", "--version"}) != 0 || run([]string{"--quiet", "--help"}) != 0 || run([]string{"--quiet"}) != 2 {
		t.Fatal("wrong CLI status")
	}
	dir := t.TempDir()
	if run([]string{"--quiet", dir}) != 1 {
		t.Fatal("empty folder accepted")
	}
	if run([]string{"--quiet", filepath.Join(dir, "file.spl7")}) != 1 {
		t.Fatal("missing file accepted")
	}
	if _, err := convert(filepath.Join(dir, "file.spl7"), ""); !errors.Is(err, os.ErrNotExist) {
		t.Fatal("missing sPlan 7 file should report a path error")
	}
}
func TestDuplicateImages(t *testing.T) {
	dir := t.TempDir()
	orig := fixturePixel()
	image := fixtureJoin(fixtureHeader(9), fixtureBox(), fixtureZlib(t, fixtureJoin(fixtureInt(len(orig)), orig)), make([]byte, 4))
	src := filepath.Join(dir, "photo.spl8")
	if err := os.WriteFile(src, fixtureFile(fixtureSheet("Фото", 102, image, image)), 0600); err != nil {
		t.Fatal(err)
	}
	for n := 0; n < 2; n++ {
		res, err := convert(src, "")
		if err != nil || res.bitmaps != 1 {
			t.Fatal(err, res)
		}
	}
	outputs, _ := filepath.Glob(filepath.Join(dir, "*.bmp"))
	if len(outputs) != 1 {
		t.Fatal(outputs)
	}
	if err := os.WriteFile(outputs[0], []byte("edited image"), 0600); err != nil {
		t.Fatal(err)
	}
	if _, err := convert(src, ""); err == nil {
		t.Fatal("no bitmap conflict")
	}
	dxfs, _ := filepath.Glob(filepath.Join(dir, "*.dxf"))
	if len(dxfs) != 2 {
		t.Fatal("extra DXF after failure")
	}
}

func TestCaseOnlyPaths(t *testing.T) {
	dir := t.TempDir()
	a, b := filepath.Join(dir, "Проба.SPL8"), filepath.Join(dir, "проба.spl8")
	if err := os.WriteFile(a, fixtureFile(fixtureSheet("A", 102, fixtureLine())), 0600); err != nil {
		t.Fatal(err)
	}
	// On a case-sensitive filesystem these can be distinct drawings.
	want := 1
	if _, err := os.Stat(b); errors.Is(err, os.ErrNotExist) {
		if err := os.WriteFile(b, fixtureFile(fixtureSheet("B", 102, fixtureLine())), 0600); err != nil {
			t.Fatal(err)
		}
		want = 2
	}
	files, problems := english.expand([]string{a, b, dir, a})
	if len(problems) != 0 || len(files) != want {
		t.Fatalf("files %v problems %v, want %d", files, problems, want)
	}
}

func TestMixedVersionsInOneFolder(t *testing.T) {
	in, out := t.TempDir(), t.TempDir()
	example := exampleSource(t, in)
	stem := strings.TrimSuffix(filepath.Base(example), ".SPL8")
	legacy := project7(page7("\xcb\xe8\xf1\xf2", label7(3, "\xca\xeb\xfe\xf7")))
	write := func(name string, data []byte) {
		t.Helper()
		if err := os.WriteFile(filepath.Join(in, name), data, 0600); err != nil {
			t.Fatal(err)
		}
	}
	write(stem+".sPl7", legacy)
	write("bad.spl7", project7(page7("ok", label7(3, "valid")), page7("bad", []byte{14, 0, 0, 0, 0})))
	write("short.spl7", legacy[:8])
	for enc, want := range map[string]string{"auto": "Ключ", "1251": "Ключ", "1252": "Êëþ÷", "utf8": ""} {
		dir := filepath.Join(out, enc)
		var log bytes.Buffer
		rc := runWithStreams([]string{"--quiet", "--encoding", enc, "-o", dir, in}, &log, &log)
		if want == "" {
			if rc != 2 {
				t.Fatalf("invalid option, got %d: %s", rc, log.String())
			}
			continue
		}
		// Both valid projects must survive the two errors. The damaged
		// second sheet must not leave even the valid first sheet behind.
		entries, err := os.ReadDir(dir)
		if rc != 1 || err != nil || len(entries) != 2 {
			t.Fatalf("batch %s: %d, %v, %v\n%s", enc, rc, entries, err, log.String())
		}
		var data []byte
		for _, suffix := range []string{".dxf", " (2).dxf"} {
			raw, err := os.ReadFile(filepath.Join(dir, stem+suffix))
			if err != nil {
				t.Fatal(err)
			}
			data = append(data, raw...)
		}
		if !bytes.Contains(data, []byte(want)) || !bytes.Contains(data, []byte("Ячейка ①")) {
			t.Fatalf("unexpected text for %s", enc)
		}
	}
}
