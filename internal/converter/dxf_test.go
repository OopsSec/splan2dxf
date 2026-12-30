package converter

import (
	"bytes"
	"errors"
	"io"
	"strings"
	"testing"
	"unicode/utf16"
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

func TestTextGroupByteLimit(t *testing.T) {
	for _, s := range []string{strings.Repeat("a", 2048), strings.Repeat("a", 2049),
		strings.Repeat("Щ", 1024) + "🔧", strings.Repeat("^", 1025), strings.Repeat("%", 2049),
		strings.Repeat("Номиналы 5%%, U^2 🔧", 400), strings.Repeat("漢", 180),
		strings.Repeat("ё", 124) + "е\u0308", strings.Repeat("👩‍🔧", 80), strings.Repeat("a", 124) + strings.Repeat("\u0308", 300)} {
		spans := textSpans(s)
		if strings.Join(spans, "") != s {
			t.Fatal("lost text")
		}
		for _, part := range spans {
			code := escapeLabel.Replace(part)
			if !utf8.ValidString(code) || len(code) == 0 || len(code) > textTagBytes || len(utf16.Encode([]rune(code)))*2 > textTagBytes {
				t.Fatalf("bad DXF TEXT, %d bytes", len(code))
			}
		}
		d := testDrawing(t, fixtureLabel(3, s))
		if err := d.emit(io.Discard); err != nil {
			t.Fatal(err)
		}
		if d.ntext != len(spans) || (len(d.warnings) > 0) != (len(spans) > 1) {
			t.Fatal("incorrect split or missing warning")
		}
	}
	if len(textSpans(strings.Repeat("a", 125))) != 1 || len(textSpans(strings.Repeat("a", 126))) != 2 || len(textSpans(strings.Repeat("漢", 83))) != 1 || len(textSpans(strings.Repeat("漢", 84))) != 2 {
		t.Fatal("wrong split threshold")
	}
}

func TestLiteralFormulaAndMirror(t *testing.T) {
	raw := fixtureLabel(3, "P=I^2 · R, 100%%")
	copy(raw[24:], fixtureFloats(100, 150, 300, 150, 300, 100, 100, 100))
	d := testDrawing(t, raw)
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	out := d.ent.String()
	if !strings.Contains(out, "P=I^ 2 · R, 100%%%%%%\r\n") || !strings.Contains(out, " 71\r\n4\r\n 72\r\n5\r\n") {
		t.Fatal("escaped text or mirror flag missing")
	}
}

func TestTextSpanCombiningSequences(t *testing.T) {
	for _, tail := range []string{"е\u0308", "👩‍🔧", "^2", "π\u0301"} {
		spans := textSpans(strings.Repeat("X", 124) + tail)
		if len(spans) != 2 || spans[1] != tail {
			t.Fatalf("split sequence %q", spans)
		}
	}
}
