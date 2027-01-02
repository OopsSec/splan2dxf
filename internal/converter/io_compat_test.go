package converter

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"unicode/utf16"
)

func stageExample(t *testing.T, dir, name string) staged {
	t.Helper()
	f, err := stageFile(filepath.Join(dir, name+".tmp"), filepath.Join(dir, name), func(w io.Writer) error {
		_, err := io.WriteString(w, "generated")
		return err
	})
	if err != nil {
		t.Fatal(err)
	}
	return f
}

func TestIORollbackLateCollision(t *testing.T) {
	dir := t.TempDir()
	first := stageExample(t, dir, "Лист (2)_001.dxf")
	second := stageExample(t, dir, "Лист (2)_002.dxf")
	if err := os.WriteFile(second.dest, []byte("someone else's drawing"), 0600); err != nil {
		t.Fatal(err)
	}
	if written, err := english.publishAll([]staged{first, second}); written != 1 || err == nil || !strings.Contains(err.Error(), second.dest) {
		t.Fatalf("missing conflict: %v", err)
	}
	if _, err := os.Lstat(first.dest); !errors.Is(err, os.ErrNotExist) {
		t.Fatalf("partial output after a failed save: %v", err)
	}
	if b, err := os.ReadFile(second.dest); err != nil || string(b) != "someone else's drawing" {
		t.Fatalf("existing file changed: %q %v", b, err)
	}
}

func TestIORollbackRespectsInterveningEdits(t *testing.T) {
	for _, replace := range []bool{false, true} {
		t.Run(fmt.Sprint("replace=", replace), func(t *testing.T) {
			dir := t.TempDir()
			f := stageExample(t, dir, "board.dxf")
			if err := publish(f.src, f.dest); err != nil {
				t.Fatal(err)
			}
			edited := "different"
			if replace {
				if err := os.Rename(f.dest, f.dest+".saved"); err != nil {
					t.Fatal(err)
				}
				// Even an identical new drawing belongs to its owner.
				edited = "generated"
			}
			if err := os.WriteFile(f.dest, []byte(edited), 0600); err != nil {
				t.Fatal(err)
			}
			if err := os.Chtimes(f.dest, f.info.ModTime(), f.info.ModTime()); err != nil {
				t.Fatal(err)
			}
			if err := f.rollback(); err != nil {
				t.Fatal(err)
			}
			if b, err := os.ReadFile(f.dest); err != nil || string(b) != edited {
				t.Fatalf("lost changed file: %q %v", b, err)
			}
		})
	}
}

func TestDialogSummaryLongPaths(t *testing.T) {
	prefix := "C:\\Схемы\\" + strings.Repeat("文", 38) + "🧰"
	suffix := "🔧" + strings.Repeat("и", 80) + "\\Плата_003.dxf"
	if len([]rune(prefix)) != 48 || len([]rune(suffix)) != 95 {
		t.Fatal("fixture does not reach the truncation boundaries")
	}
	short := prefix + "Я" + suffix
	if got := compact(short, true); got != short {
		t.Fatalf("changed an exact-fit line: %q", got)
	}
	for _, middle := range []string{"ЯЯ", strings.Repeat("Папка\\", 200)} {
		if got := compact(prefix+middle+suffix, true); got != prefix+"…"+suffix {
			t.Fatalf("lost part of the path: %q", got)
		}
	}
	if got := compact(short+"a", false); got != short+"a" {
		t.Fatalf("console summary was shortened: %q", got)
	}
}

func TestQuietKeepsLongDiagnostic(t *testing.T) {
	missing := filepath.Join(t.TempDir(), strings.Repeat("nested/", 88), "Плата.spl8")
	var out, diag bytes.Buffer
	code := runWithStreams([]string{"--quiet", "--lang", "ru", missing}, &out, &diag)
	if code != 1 || !strings.Contains(diag.String(), missing) {
		t.Fatalf("exit %d, missing path in %q", code, diag.String())
	}
}

func TestIOQuietReportsFullBatch(t *testing.T) {
	dir := t.TempDir()
	args := []string{"--quiet", "--lang", "en"}
	var expected []string
	for i := 1; i <= 7; i++ {
		stem := filepath.Join(dir, fmt.Sprintf("Схема Ω (№%d)", i))
		good, bad := stem+".SPL8", stem+".spl7"
		if err := os.WriteFile(good, fixtureFile(fixtureSheet("A", 102, fixtureLine())), 0600); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(bad, []byte("legacy"), 0600); err != nil {
			t.Fatal(err)
		}
		args = append(args, good, bad)
		expected = append(expected, stem+".dxf", bad)
	}
	var out, diag bytes.Buffer
	if code := runWithStreams(args, &out, &diag); code != 1 || out.Len() > 0 {
		t.Fatalf("exit %d stdout %q", code, out.String())
	}
	for _, path := range expected {
		if !strings.Contains(diag.String(), path) {
			t.Errorf("path not reported: %s", path)
		}
	}
}

func TestIOBlockedOutput(t *testing.T) {
	dir := t.TempDir()
	input := exampleSource(t, dir)
	occupied := filepath.Join(dir, "occupied")
	if err := os.WriteFile(occupied, []byte("existing data"), 0600); err != nil {
		t.Fatal(err)
	}
	var out, diag bytes.Buffer
	rc := runWithStreams([]string{"--quiet", "--lang", "ru", "-o", occupied, input}, &out, &diag)
	if rc != 1 || !strings.Contains(diag.String(), "нет доступа для записи") {
		t.Fatalf("exit %d: %s", rc, diag.String())
	}
	if b, err := os.ReadFile(occupied); err != nil || string(b) != "existing data" {
		t.Fatalf("output blocker changed %q %v", b, err)
	}
	files, err := os.ReadDir(dir)
	if err != nil || len(files) != 2 {
		t.Fatalf("unexpected files %v %v", files, err)
	}
}

func TestIOEmptyPathsAreNeverCurrentFolder(t *testing.T) {
	for _, args := range [][]string{{""}, {"-o", "", "file.spl8"}, {"-o=", "file.spl8"}} {
		var out, diag bytes.Buffer
		if code := runWithStreams(append([]string{"--quiet"}, args...), &out, &diag); code != 2 || diag.Len() == 0 {
			t.Errorf("args %q: code %d diagnostic %q", args, code, diag.String())
		}
	}
}

func TestIOSelectionParts(t *testing.T) {
	path := `C:\Схемы 🧰`
	name := "первый файл.spl8"
	full := path + `\` + name
	offset := len(utf16.Encode([]rune(path))) + 1
	for _, tt := range []struct {
		text string
		want []string
	}{
		{full + "\x00stale.spl8\x00\x00", []string{full}},
		{path + "\x00" + name + "\x00日本.SPL8\x00\x00", []string{path, name, "日本.SPL8"}},
		{path + "\x00" + name + "\x00unfinished", nil},
		{path + "\x00\x00", nil},
	} {
		parts := selectionParts(utf16.Encode([]rune(tt.text)), offset)
		if len(parts) != len(tt.want) {
			t.Fatalf("%q: got %d paths, want %d", tt.text, len(parts), len(tt.want))
		}
		for i, s := range parts {
			if got := string(utf16.Decode(s)); got != tt.want[i] {
				t.Errorf("path %d: got %q, want %q", i, got, tt.want[i])
			}
		}
	}
}

func TestIOQuietAfterUnknownOption(t *testing.T) {
	var out, diag bytes.Buffer
	if code := runWithStreams([]string{"--invalid", "--quiet"}, &out, &diag); code != 2 || diag.Len() == 0 || out.Len() != 0 {
		t.Fatalf("exit %d stdout %q stderr %q", code, out.String(), diag.String())
	}
}

// Simulate a second process publishing the same bitmap after the initial
// directory check. Even a later failure must not remove that shared file.
func TestSharedImagePublishedDuringSave(t *testing.T) {
	for _, tc := range []struct {
		content               string
		lateConflict, success bool
	}{
		{"generated", false, true}, {"different", false, false}, {"generated", true, false},
	} {
		dir := t.TempDir()
		first, image := stageExample(t, dir, "panel.dxf"), stageExample(t, dir, "SP_1.bmp")
		if err := os.WriteFile(image.dest, []byte(tc.content), 0600); err != nil {
			t.Fatal(err)
		}
		queue := []staged{first, image}
		if tc.lateConflict {
			last := stageExample(t, dir, "SP_2.bmp")
			if err := os.WriteFile(last.dest, []byte("different"), 0600); err != nil {
				t.Fatal(err)
			}
			queue = append(queue, last)
		}
		if written, err := english.publishAll(queue); written != 1 || (err == nil) != tc.success {
			t.Errorf("%+v: %d files published, %v", tc, written, err)
		}
		if _, err := os.Stat(first.dest); (err == nil) != tc.success {
			t.Errorf("unexpected DXF status: %v", err)
		}
		if b, err := os.ReadFile(image.dest); err != nil || string(b) != tc.content {
			t.Fatalf("shared bitmap changed %q %v", b, err)
		}
	}
}

func TestConcurrentExportsKeepCompleteSets(t *testing.T) {
	const copies = 8
	source := filepath.Join(t.TempDir(), "Модуль.spl8")
	drawing := fixtureFile(fixtureSheet("A", 102, fixtureLine()), fixtureSheet("B", 102, fixtureLine()))
	if err := os.WriteFile(source, drawing, 0600); err != nil {
		t.Fatal(err)
	}
	for _, archive := range []bool{false, true} {
		root := t.TempDir()
		start := make(chan struct{})
		done := make(chan error, copies)
		for range copies {
			go func() {
				<-start
				_, err := english.export(source, root, archive, false)
				done <- err
			}()
		}
		close(start)
		for range copies {
			if err := <-done; err != nil {
				t.Error(err)
			}
		}
		suffixes := []string{"_001.dxf", "_002.dxf"}
		if archive {
			suffixes = []string{".zip"}
		}
		for n := 1; n <= copies; n++ {
			prefix := "Модуль"
			if n > 1 {
				prefix += fmt.Sprintf(" (%d)", n)
			}
			for _, suffix := range suffixes {
				name := filepath.Join(root, prefix+suffix)
				if stat, err := os.Stat(name); err != nil || stat.Size() == 0 {
					t.Errorf("empty or missing %s: %v", name, err)
				}
			}
		}
	}
}

func TestQuietReportsRasterDependencies(t *testing.T) {
	dir := t.TempDir()
	data := fixturePixel()
	img := fixtureJoin(fixtureHeader(9), fixtureBox(), fixtureZlib(t, fixtureJoin(fixtureInt(len(data)), data)), make([]byte, 4))
	raw := fixtureFile(fixtureSheet("Image", 102, img, img), fixtureSheet("Wire", 102, fixtureLine()))
	for _, name := range []string{"Board.spl8", "Copy.spl8"} {
		if err := os.WriteFile(filepath.Join(dir, name), raw, 0600); err != nil {
			t.Fatal(err)
		}
	}
	for _, test := range []struct {
		options []string
		want    int
	}{
		{[]string{"--lang=en"}, 1},
		{[]string{"--lang=ru", "--sheets=1"}, 1}, // reuse the existing file
		{[]string{"--sheets=2"}, 0},
		{[]string{"--zip"}, 0},
	} {
		var log bytes.Buffer
		args := append([]string{"--quiet"}, test.options...)
		if code := runWithStreams(append(args, dir), &log, &log); code != 0 {
			t.Fatalf("exit %d: %s", code, log.String())
		}
		files, err := filepath.Glob(filepath.Join(dir, "SP_*.bmp"))
		if err != nil || len(files) != 1 {
			t.Fatalf("bitmap files %v: %v", files, err)
		}
		if n := strings.Count(log.String(), files[0]); n != test.want {
			t.Errorf("%q: %s listed %d times, want %d: %s", args, files[0], n, test.want, log.String())
		}
	}
}
