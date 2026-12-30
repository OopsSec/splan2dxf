package converter

import (
	"bytes"
	"fmt"
	"math"
	"strings"
	"testing"
)

// Check the intended validation branch, not just whether parsing failed.
// A late failure must not return a partially converted set of sheets.
func expectLimitError(t *testing.T, data []byte, key messageKey, args ...any) {
	t.Helper()
	sheets, err := english.parseSPL(data)
	want := fmt.Sprintf(english.tr(key), args...)
	if sheets != nil || err == nil || !strings.Contains(err.Error(), "0x") || !strings.Contains(err.Error(), want) {
		t.Fatalf("expected %q with offset and no sheets, got %d sheets and %v", want, len(sheets), err)
	}
}

func TestLimitInputLength(t *testing.T) {
	if testing.Short() {
		t.Skip("reserves a 256 MiB byte slice")
	}
	// Only a short prefix is used. At exactly the limit the parser must
	// reach the deliberately oversized footer. One byte more fails earlier.
	data := make([]byte, splMaxInput+1)
	valid := fixtureFile(fixtureSheet("A", 102))
	copy(data, valid)
	expectLimitError(t, data[:splMaxInput], msgFooterLength, splMaxInput-len(valid)+102)
	expectLimitError(t, data, msgFileSize, splMaxInput>>20)
}

func TestLimitSheetCount(t *testing.T) {
	// Exercise actual sheet transitions and both supported footer lengths.
	a, b := fixtureSheet("A", 102), fixtureSheet("B", 104, fixtureLine())
	pages := make([][]byte, splMaxSheets+1)
	for i := range pages {
		if i%2 == 0 {
			pages[i] = a
		} else {
			pages[i] = b
		}
	}
	for _, n := range []int{1, splMaxSheets - 1, splMaxSheets} {
		ss := fixtureParse(t, fixtureFile(pages[:n]...))
		if len(ss) != n {
			t.Fatalf("got %d sheets, want %d", len(ss), n)
		}
		for i, s := range ss {
			if s.Footer != 102+2*(i%2) || len(s.Items) != i%2 {
				t.Fatalf("misread sheet %d", i+1)
			}
		}
	}
	expectLimitError(t, fixtureFile(pages...), msgCount, english.tr(msgSheets), splMaxSheets+1, splMaxSheets)
	expectLimitError(t, fixtureFile(), msgNoSheets)
}

func limitSheet(w, h, grid int) []byte {
	// The name is empty. Its four-byte length precedes height, width and grid.
	page := fixtureSheet("", 102, fixtureLine())
	copy(page[4:], fixtureInt(h))
	copy(page[8:], fixtureInt(w))
	copy(page[12:], fixtureInt(grid))
	return page
}

func TestLimitSheetDimensions(t *testing.T) {
	for _, tc := range []struct {
		w, h, grid int
		valid      bool
	}{
		{1, 1, 0, true}, {1, 100000, 1, true}, {100000, 1, 99999, true}, {100000, 100000, 100000, true},
		{0, 210, 1, false}, {297, 0, 1, false}, {100001, 210, 1, false}, {297, 100001, 1, false},
		{297, 210, -1, false}, {297, 210, 100001, false},
	} {
		raw := fixtureFile(limitSheet(tc.w, tc.h, tc.grid))
		if !tc.valid {
			expectLimitError(t, raw, msgSheetSize, tc.w, tc.h, tc.grid)
			continue
		}
		s := fixtureParse(t, raw)[0]
		if s.W != tc.w || s.H != tc.h {
			t.Fatalf("got %d x %d, expected %d x %d", s.W, s.H, tc.w, tc.h)
		}
	}
}

func TestLimitDepth(t *testing.T) {
	group := fixtureJoin([]byte{6}, fixtureInt(0))
	for _, n := range []int{splMaxDepth - 1, splMaxDepth, splMaxDepth + 1} {
		leaf := fixtureJoin(bytes.Repeat(group, n), fixtureLine())
		raw := fixtureFile(fixtureSheet("A", 102, leaf))
		if n > splMaxDepth {
			expectLimitError(t, raw, msgDepth)
			continue
		}
		o := fixtureParse(t, raw)[0].Items[0]
		for depth := 0; depth < n; depth++ {
			if o.Kind != 6 || len(o.Kids) != 1 {
				t.Fatalf("bad group at depth %d", depth)
			}
			o = o.Kids[0]
		}
		if o.Kind != 4 {
			t.Fatalf("lost the line at depth %d", n)
		}
	}
}

func TestLimitUTF16(t *testing.T) {
	// The final two UTF-16 units form one supplementary code point.
	// Verify exact consumption by reading the field immediately after it.
	b := make([]byte, 4+2*splMaxUnits+4)
	copy(b, fixtureInt(splMaxUnits))
	for i := 4; i < len(b)-8; i += 2 {
		b[i] = 'A'
	}
	copy(b[len(b)-8:], fixtureText("🔧")[4:])
	copy(b[len(b)-4:], fixtureInt(123))
	r := splReader{data: b, budget: splMaxDecoded}
	s := r.text()
	if r.err != nil || len(s) != splMaxUnits-2+len("🔧") || !strings.HasSuffix(s, "🔧") || r.number() != 123 {
		t.Fatalf("wrong UTF-16 boundary at offset %d, error %v", r.pos, r.err)
	}
	for _, n := range []int{-1, splMaxUnits + 1} {
		// No string payload is needed. Reject the count before reading it.
		raw := fixtureJoin([]byte("\x07SPLAN80"), make([]byte, 9), fixtureInt(n))
		expectLimitError(t, raw, msgCount, english.tr(msgUnits), n, splMaxUnits)
	}
}

func TestLimitRecordCount(t *testing.T) {
	// Count records across nested groups and the two implicit component
	// labels. Seed the global counter to avoid allocating a million items.
	const records = 6 // component, group, line, contact, designation, value
	r := splReader{data: fixtureJoin(fixturePart(), fixtureLine()), objects: splMaxObjects - records, budget: splMaxDecoded}
	if got := r.items(1, 0); r.err != nil || len(got) != 1 || r.objects != splMaxObjects {
		t.Fatalf("count at component boundary: %d, err %v", r.objects, r.err)
	}
	pos := r.pos
	if extra := r.items(1, 0); extra != nil || r.err == nil || r.pos != pos {
		t.Fatalf("unexpected result at record limit: pos %d, err %v", r.pos, r.err)
	}
	page := fixtureSheet("", 102)
	// The last index on disk is one less than the number of records.
	copy(page[28:], fixtureInt(splMaxObjects))
	expectLimitError(t, fixtureFile(page), msgCount, english.tr(msgSheetObjects), splMaxObjects+1, splMaxObjects)
}

func TestLimitDecodedBudget(t *testing.T) {
	// reserve tracks estimated decoded storage, not process memory. Fill
	// the counter in two stages and charge a real record for the final bytes.
	const lineCost = 8 + 320 + 2*16 // pointer, object, two decoded points
	for _, shortage := range []int{0, 1} {
		r := splReader{data: fixtureLine(), budget: splMaxDecoded}
		if !r.reserve(splMaxDecoded - lineCost + shortage) {
			t.Fatal(r.err)
		}
		got := r.items(1, 0)
		if shortage == 0 {
			if r.err != nil || len(got) != 1 || r.budget != 0 || !r.reserve(0) {
				t.Fatalf("budget %d, err %v", r.budget, r.err)
			}
			if r.reserve(1) {
				t.Fatal("accepted a byte past the budget")
			}
		} else if got != nil {
			t.Fatal("returned partially decoded items")
		}
		want := fmt.Sprintf(english.tr(msgDecodedSize), splMaxDecoded>>20)
		if r.err == nil || !strings.Contains(r.err.Error(), want) {
			t.Fatalf("budget error: %v", r.err)
		}
	}
}

func TestLimitCoordinate(t *testing.T) {
	const bound float32 = 1e8
	for _, sign := range []float32{-1, 1} {
		raw := fixtureFile(fixtureSheet("A", 102, fixtureJoin(fixtureHeader(8), fixtureFloats(sign*bound, 0))))
		if x := fixtureParse(t, raw)[0].Items[0].Points[0].X; x != float64(sign*bound) {
			t.Fatalf("changed coordinate: %g", x)
		}
		over := sign * math.Nextafter32(bound, math.MaxFloat32)
		raw = fixtureFile(fixtureSheet("A", 102, fixtureJoin(fixtureHeader(8), fixtureFloats(over, 0))))
		expectLimitError(t, raw, msgCoordinate)
	}
}

// A 104-byte footer and empty next name also look like a shorter footer
// plus a shifted 65536 x 65536 header. Only one candidate has a real line.
func TestLimitUnnamedSheetAfterLongFooter(t *testing.T) {
	for _, grid := range []int{0, 1} {
		raw := fixtureFile(fixtureSheet("start", 104), limitSheet(1, 1, grid))
		ss := fixtureParse(t, raw)
		if len(ss) != 2 || ss[0].Footer != 104 || ss[1].W != 1 || ss[1].H != 1 || len(ss[1].Items) != 1 {
			t.Fatalf("lost sheet after long footer at grid %d", grid)
		}
	}
}
