package main

import (
	"bytes"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"testing"
)

// Go 1.23 does not yet provide testing.T.Chdir.
func batchWorkingDir(t *testing.T) string {
	t.Helper()
	dir := t.TempDir()
	old, err := os.Getwd()
	if err != nil {
		t.Fatal(err)
	}
	if err := os.Chdir(dir); err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		if err := os.Chdir(old); err != nil {
			t.Error(err)
		}
	})
	return dir
}

func TestBatchMissingOptionValues(t *testing.T) {
	dir := batchWorkingDir(t)
	src := exampleSource(t, dir)
	for _, args := range [][]string{
		{"--quiet", "-o", "--zip", src},
		{"--quiet", "--o", "--version", src},
		{"--quiet", "-o", "-h", src},
		{"--quiet", "-o", "--", src},
		{"--quiet", "-o", "--lang=en", src},
		{"-o", "--quiet", src},
		{"--lang", "--quiet", src},
		{"--invalid", "--quiet=true", src},
	} {
		var stdout, stderr bytes.Buffer
		if rc := runWithStreams(args, &stdout, &stderr); rc != 2 || stdout.Len() != 0 || stderr.Len() == 0 {
			t.Errorf("%q: exit %d, stdout %q, stderr %q", args, rc, stdout.String(), stderr.String())
		}
	}
	if entries, err := os.ReadDir(dir); err != nil || len(entries) != 1 {
		t.Errorf("unexpected output: %v %v", entries, err)
	}
}

func TestBatchLiteralFlagNames(t *testing.T) {
	dir := batchWorkingDir(t)
	if err := os.Rename(exampleSource(t, dir), "--zip.spl8"); err != nil {
		t.Fatal(err)
	}
	var stdout, stderr bytes.Buffer
	for i, args := range [][]string{
		{"--quiet", "-o=--zip", "--", "--zip.spl8"},
		{"--quiet", "-o", "." + string(os.PathSeparator) + "--zip", "--", "--zip.spl8"},
	} {
		if rc := runWithStreams(args, &stdout, &stderr); rc != 0 {
			t.Fatalf("exit %d: %s", rc, stderr.String())
		}
		name := []string{"--zip.dxf", "--zip (2).dxf"}[i]
		if _, err := os.Stat(filepath.Join(dir, "--zip", name)); err != nil {
			t.Fatal(err)
		}
	}
}

func TestBatchLinkedParent(t *testing.T) {
	if runtime.GOOS == "windows" {
		t.Skip("Windows resolves .. before following a directory link")
	}
	dir := batchWorkingDir(t)
	if err := os.MkdirAll("backend/folder", 0700); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink("backend/folder", "current"); err != nil {
		t.Skip(err)
	}
	for p, label := range map[string]string{"backend/Board.spl8": "CORRECT", "Board.spl8": "OTHER"} {
		if err := os.WriteFile(p, fixtureFile(fixtureSheet("A", 102, fixtureLabel(3, label))), 0600); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.Symlink("Board.spl8", "backend/Alias.spl8"); err != nil {
		t.Fatal(err)
	}
	for _, prefix := range []string{"", dir + "/"} {
		via := prefix + "current/../"
		var stdout, stderr bytes.Buffer
		args := []string{"--quiet", "-o", via + "new/folder", via + "Board.spl8", via + "Alias.spl8"}
		if rc := runWithStreams(args, &stdout, &stderr); rc != 0 {
			t.Fatalf("exit %d: %s", rc, stderr.String())
		}
		for _, name := range []string{"Board", "Alias"} {
			if prefix != "" {
				name += " (2)"
			}
			data, err := os.ReadFile("backend/new/folder/" + name + ".dxf")
			if err != nil || !bytes.Contains(data, []byte("CORRECT")) {
				t.Errorf("wrong source or destination for %s: %v", name, err)
			}
		}
	}
	if _, err := os.Stat("new"); !os.IsNotExist(err) {
		t.Error("created output in the wrong folder")
	}
}

func TestBatchLargeSheetNumberOrder(t *testing.T) {
	dir := t.TempDir()
	for count, first := range map[int]string{1: "Panel.dxf", 2: "Panel_001.dxf", 1000: "Panel_0001.dxf"} {
		names, err := english.names(dir, "Panel", count)
		if err != nil {
			t.Fatal(err)
		}
		if len(names) != count || filepath.Base(names[0]) != first || !slices.IsSorted(names) {
			t.Errorf("%d sheets: filenames do not sort in source order, expected first name %s", count, first)
		}
	}
}
