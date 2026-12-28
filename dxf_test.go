package main

import (
	"bytes"
	"errors"
	"io"
	"strings"
	"testing"
	"unicode/utf8"
)

func testDrawing(t *testing.T, records ...[]byte) *drawing {
	t.Helper()
	pages := fixtureParse(t, fixtureFile(fixtureSheet("Example", 102, records...)))
	return &drawing{sheet: pages[0], next: 255, bitmaps: map[string][]byte{}, warnings: map[string]int{}}
}

func TestDXFCoordinateSystemAndAttributes(t *testing.T) {
	d := testDrawing(t, fixtureLine(), fixtureLabel(3, "ΔU ± 1 µV"))
	var buf bytes.Buffer
	if err := d.emit(&buf); err != nil {
		t.Fatal(err)
	}
	if d.count != 4 || d.ntext != 1 {
		t.Fatalf("got %d graphics, %d texts", d.count, d.ntext)
	}
	// Values are group-code pairs from the actual ASCII DXF, not a snapshot
	// of the whole file. Handles and timestamps may vary between exports.
	s := strings.ReplaceAll(buf.String(), "\r\n", "\n")
	for _, fragment := range []string{
		"AcDbLine\n 10\n-0.45\n 20\n207.5\n 30\n0\n 11\n103\n 21\n103\n",
		"420\n1193046\n370\n20\n",
		"  1\nΔU ± 1 µV\n  7\nSP_ARIAL_0\n 72\n5\n",
		"1000\ndot_end\n1070\n0\n",
		"1000\narrow\n1070\n1\n",
	} {
		if !strings.Contains(s, fragment) {
			t.Errorf("missing DXF fields %q", fragment)
		}
	}
}

func TestDXFInvalidShapeWritesNoData(t *testing.T) {
	flat := fixtureJoin(fixtureHeader(5), fixtureInt(1), fixtureFloats(10, 10, 20, 20), make([]byte, 27))
	d := testDrawing(t, fixtureLine(), flat)
	var dst bytes.Buffer
	if err := d.emit(&dst); err == nil || dst.Len() != 0 {
		t.Fatalf("expected rejection before writing output, got %v and %d bytes", err, dst.Len())
	}
}

func TestDXFWriterErrors(t *testing.T) {
	d := testDrawing(t, fixtureLine())
	r, w := io.Pipe()
	r.Close()
	defer w.Close()
	if err := d.emit(w); !errors.Is(err, io.ErrClosedPipe) {
		t.Fatalf("missing write error: %v", err)
	}
}

func TestDXFMetadataUTF8(t *testing.T) {
	for limit, want := range map[int]string{0: "", 1: "A", 2: "A", 3: "AБ", 6: "AБ", 7: "AБ🔧", 12: "AБ🔧 C"} {
		if got := clip("AБ🔧\nC", limit); got != want || !utf8.ValidString(got) {
			t.Errorf("limit %d: got %q, want %q", limit, got, want)
		}
	}
}
