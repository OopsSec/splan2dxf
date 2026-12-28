package main

import (
	"fmt"
	"io"
	"strings"
	"testing"
)

// Duplicate both endpoints. Markers must follow the first nonzero segment,
// including when a cubic curve has a zero derivative at an endpoint.
func TestDXFEndpointMarkers(t *testing.T) {
	for _, tc := range []struct {
		code   byte
		role   string
		hollow bool
	}{
		{1, "open_arrow", true},
		{2, "arrow", false},
		{3, "arrow", false},
		{6, "open_diamond", true},
		{7, "filled_diamond", false},
		{8, "open_square", true},
		{9, "filled_square", false},
		{11, "reverse_arrow", false},
		{12, "open_reverse_arrow", true},
	} {
		t.Run(fmt.Sprintf("%d_%s", tc.code, tc.role), func(t *testing.T) {
			header := fixtureHeader(12)
			header[11] = 1 // A dashed path must not turn the marker into a dashed outline.
			tail := make([]byte, 21)
			tail[5], tail[6], tail[7] = tc.code, tc.code, 4
			wire := fixtureJoin(header, fixtureInt(3), fixtureFloats(100, 100, 100, 100, 250, 300, 250, 300), tail)
			d := testDrawing(t, wire)
			if err := d.emit(io.Discard); err != nil {
				t.Fatal(err)
			}
			kind, masks := "SOLID", 0
			if tc.hollow {
				kind, masks = "LWPOLYLINE", 2
			}
			s := strings.ReplaceAll(d.ent.String(), "\r\n", "\n")
			if len(d.warnings) != 0 || d.count != 3+masks || d.nmasks != masks ||
				strings.Count(s, "\nSP_MARK\n") != 2+masks || strings.Count(s, "\nSP_DASH\n") != 1 ||
				strings.Count(s, "\n"+kind+"\n") != 2 {
				t.Fatalf("unexpected path or marker output: %s", s)
			}
			for side := 0; side < 2; side++ {
				suffix := fmt.Sprintf("\n1070\n%d\n", side)
				at := strings.Index(s, "\n"+tc.role+suffix)
				mask := strings.Index(s, "\nmarker_mask"+suffix)
				if at < 0 || (tc.hollow && (mask < 0 || mask >= at)) {
					t.Fatalf("wrong marker or mask order at side %d", side)
				}
			}
			if tc.code == 12 {
				// A size-4 reverse arrow points 4 mm into the diagonal at each end.
				for _, apex := range []string{"12.4\n 20\n196.8", "22.6\n 20\n183.2"} {
					if !strings.Contains(s, " 70\n1\n 10\n"+apex+"\n") {
						t.Errorf("missing inward apex %q", apex)
					}
				}
			}
		})
	}
}

func TestDXFUnrecognizedMarkerStillWarns(t *testing.T) {
	wire := fixtureLine()
	tail := wire[len(wire)-21:]
	tail[5], tail[6] = 13, 0
	d := testDrawing(t, wire)
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	if d.count != 1 || d.warnings[fmt.Sprintf(d.lang.tr(msgLineEnd), 13)] != 1 {
		t.Fatalf("unrecognized marker: %d entities, %v", d.count, d.warnings)
	}
}
