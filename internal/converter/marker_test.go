package converter

import (
	"fmt"
	"io"
	"math"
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
			if tc.code == 3 {
				kind = "LWPOLYLINE"
			}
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
				// Both reverse tips are 4.08 mm from their respective ends.
				apices := strings.Split(s, " 70\n1\n 10\n")
				if len(apices) != 3 {
					t.Fatalf("expected two closed markers, got %d", len(apices)-1)
				}
				for i, want := range [][2]float64{{12.448, 196.736}, {22.552, 183.264}} {
					var x, y float64
					if _, err := fmt.Sscanf(apices[i+1], "%f\n 20\n%f", &x, &y); err != nil ||
						math.Hypot(x-want[0], y-want[1]) > .001 {
						t.Errorf("unexpected apex at %f, %f", x, y)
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

// Read back a sample of the vendor-viewer chart in millimetres. The
// tolerance includes pixel rounding and the estimated stroke boundary.
func TestMarkerChart(t *testing.T) {
	for _, tc := range []struct {
		pen, size byte
		length    float64
	}{
		{1, 0, .70}, {2, 0, 1}, {5, 0, 2.05}, {10, 0, 3.75},
		{1, 1, .95}, {2, 1, 1.45}, {5, 1, 2.85}, {10, 1, 5.25},
		{1, 2, 1.35}, {2, 2, 2.05}, {5, 2, 4.10}, {10, 2, 7.50},
		{1, 3, 1.95}, {2, 3, 2.9}, {5, 3, 5.8}, {10, 3, 10.6},
		{1, 4, 2.70}, {2, 4, 4.10}, {5, 4, 8.15}, {10, 4, 15},
	} {
		wire := fixtureLine()
		wire[3] = tc.pen
		tail := wire[len(wire)-21:]
		tail[5], tail[6], tail[7] = 0, 3, tc.size
		d := testDrawing(t, wire)
		if err := d.emit(io.Discard); err != nil {
			t.Fatal(err)
		}
		path := strings.Split(strings.ReplaceAll(d.ent.String(), "\r\n", "\n"), "AcDbPolyline\n 90\n3\n 70\n0\n")
		if len(path) != 2 || d.nmasks != 0 {
			t.Fatal("expected two wings with an open base")
		}
		var x0, y0, x1, y1, x2, y2 float64
		if _, err := fmt.Sscanf(path[1], " 10\n%f\n 20\n%f\n 10\n%f\n 20\n%f\n 10\n%f\n 20\n%f", &x0, &y0, &x1, &y1, &x2, &y2); err != nil {
			t.Fatal(err)
		}
		length := math.Hypot((x0+x2)/2-x1, (y0+y2)/2-y1)
		if math.Abs(length-tc.length) > .08 || x1 != 103 || y1 != 103 {
			t.Errorf("pen %d size %d: length %.3f at %.3f, %.3f", tc.pen, tc.size, length, x1, y1)
		}
	}
}
