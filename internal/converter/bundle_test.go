package converter

import (
	"archive/zip"
	"bytes"
	"io"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestBundlePortable(t *testing.T) {
	dir := t.TempDir()
	src := filepath.Join(dir, "Пример №1.spl8")
	bmp := fixturePixel()
	image := fixtureJoin(fixtureHeader(9), fixtureBox(), fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp)), make([]byte, 4))
	blob := fixtureFile(fixtureSheet("../x", 102, image, fixtureLine()), fixtureSheet("B", 104, image))
	previous := strings.TrimSuffix(src, ".spl8") + ".zip"
	for path, b := range map[string][]byte{src: blob, previous: []byte("previous"), filepath.Join(dir, "unrelated.bmp"): bmp} {
		if err := os.WriteFile(path, b, 0600); err != nil {
			t.Fatal(err)
		}
	}
	var out, diag bytes.Buffer
	if code := runWithStreams([]string{"--lang=ru", "--quiet", "--zip", src}, &out, &diag); code != 0 || diag.Len() != 0 || !strings.Contains(out.String(), " (2).zip") {
		t.Fatalf("exit %d: %s %s", code, out.String(), diag.String())
	}
	z, err := zip.OpenReader(strings.TrimSuffix(src, ".spl8") + " (2).zip")
	if err != nil {
		t.Fatal(err)
	}
	defer z.Close()
	data := map[string][]byte{}
	var raster string
	for _, file := range z.File {
		r, err := file.Open()
		if err != nil {
			t.Fatal(err)
		}
		data[file.Name], err = io.ReadAll(r)
		r.Close()
		if err != nil {
			t.Fatal(err)
		}
		if strings.HasPrefix(file.Name, "SP_") && strings.HasSuffix(file.Name, ".bmp") {
			raster = file.Name
		}
	}
	if len(z.File) != 3 || !bytes.Equal(data[raster], bmp) {
		t.Fatal("wrong bitmap set")
	}
	for _, name := range []string{"Sheet_001.dxf", "Sheet_002.dxf"} {
		if !bytes.Contains(data[name], []byte("\r\n"+raster+"\r\n")) || !bytes.HasSuffix(data[name], []byte("EOF\r\n")) {
			t.Fatalf("bad DXF %s", name)
		}
	}
	if old, e := os.ReadFile(previous); e != nil || string(old) != "previous" {
		t.Fatal("overwrote original ZIP")
	}
	if files, e := os.ReadDir(dir); e != nil || len(files) != 4 {
		t.Fatal("unexpected files beside ZIP")
	}
}

func TestBundleRejectLaterSheet(t *testing.T) {
	dir := t.TempDir()
	src := filepath.Join(dir, "bad.spl8")
	blob := fixtureFile(fixtureSheet("a", 102, fixtureLine()), fixtureSheet("b", 102, fixtureLabel(3, "bad\nline")))
	if err := os.WriteFile(src, blob, 0600); err != nil {
		t.Fatal(err)
	}
	_, err := english.export(src, dir, true, false)
	if err == nil || !strings.Contains(err.Error(), "Sheet 2") {
		t.Fatal(err)
	}
	if files, e := os.ReadDir(dir); e != nil || len(files) != 1 || files[0].Name() != "bad.spl8" {
		t.Fatal("partial archive")
	}
}
