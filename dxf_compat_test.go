package main

import (
	"bytes"
	"io"
	"strconv"
	"strings"
	"testing"
)

// Exercise the serialized file. DXF readers may repair some missing symbols
// automatically, so check references and counts before loading the drawing.
func TestDXFReferencesAndClasses(t *testing.T) {
	header := fixtureHeader(2)
	header[2] = 0
	mask := fixtureJoin(header, fixtureBox(), fixtureFloats(100, 100), make([]byte, 31))
	bmp := fixturePixel()
	img := fixtureJoin(fixtureHeader(9), fixtureBox(),
		fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp)), make([]byte, 4))
	d := testDrawing(t, fixturePart(), mask, img, img)
	var output bytes.Buffer
	if err := d.emit(&output); err != nil {
		t.Fatal(err)
	}
	lines := strings.Split(strings.TrimSuffix(output.String(), "\r\n"), "\r\n")
	if len(lines)%2 != 0 {
		t.Fatal("incomplete DXF tag")
	}
	counts, classes := map[string]int{}, map[string]int{}
	layers, handles := map[string]bool{}, map[string]bool{}
	var refs, used []string
	var kind, class, section string
	var seed, largest int64
	for i := 0; i < len(lines); i += 2 {
		code, err := strconv.Atoi(strings.TrimSpace(lines[i]))
		if err != nil {
			t.Fatal(err)
		}
		v := lines[i+1]
		switch {
		case code == 0:
			kind = v
			counts[kind]++
		case kind == "SECTION" && code == 2 && lines[i-1] == "SECTION":
			section = v
		case section == "HEADER":
			if code == 5 && lines[i-1] == "$HANDSEED" {
				seed, err = strconv.ParseInt(v, 16, 64)
			}
		case kind == "CLASS" && code == 1:
			class = v
		case kind == "CLASS" && code == 91:
			classes[class], err = strconv.Atoi(v)
		case kind == "LAYER" && code == 2:
			layers[v] = true
		case code == 8 && (section == "ENTITIES" || section == "BLOCKS"):
			used = append(used, v)
		case (code == 5 && kind != "DIMSTYLE") || code == 105:
			h, e := strconv.ParseInt(v, 16, 64)
			if e != nil || h <= 0 || handles[v] {
				t.Fatalf("invalid or duplicate handle %q", v)
			}
			handles[v] = true
			largest = max(largest, h)
		case (code >= 330 && code <= 369) || (code >= 390 && code <= 399):
			if v != "0" {
				refs = append(refs, v)
			}
		}
		if err != nil {
			t.Fatal(err)
		}
	}
	if seed <= largest || counts["CLASS"] != len(classes) ||
		classes["IMAGE"] != 2 || classes["IMAGEDEF"] != 1 || classes["WIPEOUT"] != 1 {
		t.Fatalf("wrong HANDSEED %X or class counts %v", seed, classes)
	}
	for class, n := range classes {
		if counts[class] != n {
			t.Errorf("class %s declares %d instances, found %d", class, n, counts[class])
		}
	}
	for _, ref := range refs {
		if !handles[ref] {
			t.Errorf("missing handle %s", ref)
		}
	}
	for _, layer := range used {
		if !layers[layer] {
			t.Errorf("missing layer %s", layer)
		}
	}
}

func TestDXFRepeatedPoints(t *testing.T) {
	wire := func(kind, marker byte, coords ...float32) []byte {
		tail := make([]byte, 21)
		tail[6] = marker
		return fixtureJoin(fixtureHeader(kind), fixtureInt(len(coords)/2-1), fixtureFloats(coords...), tail)
	}
	d := testDrawing(t,
		wire(4, 0, 10, 10, 10, 10),
		wire(4, 5, 20, 20, 20, 20, 20, 20),
		wire(12, 3, 40, 40, 40, 40, 40, 40, 40, 40),
		wire(12, 0, 0, 0, 0, 0, 10, 10, 20, 0),
		wire(4, 0, 0, 0, 10, 10, 20, 0, 0, 0),
	)
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	s := d.ent.String()
	if d.count != 3 || d.warnings[d.lang.tr(msgZeroLine)] != 3 ||
		!strings.Contains(s, "\r\ndot_end\r\n") || !strings.Contains(s, "\r\nLWPOLYLINE\r\n") ||
		!strings.Contains(s, "AcDbSpline\r\n210\r\n0\r\n220\r\n0\r\n230\r\n1\r\n 70\r\n8\r\n") {
		t.Fatal("wrong marker, loop, planar spline or collapsed-path count")
	}
}

func TestDXFDegenerateFills(t *testing.T) {
	polygon := func(color int, coords ...float32) []byte {
		head := fixtureHeader(5)
		head[2] = 0
		copy(head[15:], fixtureInt(color))
		return fixtureJoin(head, fixtureInt(len(coords)/2-1), fixtureFloats(coords...), make([]byte, 27))
	}
	d := testDrawing(t,
		polygon(255, 10, 10, 15, 15, 20, 20),
		polygon(0xffffff, 10, 10, 15, 15, 20, 20),
		polygon(255, 10, 10, 10, 10, 20, 20, 20, 20, 10, 10),
		polygon(255, 10, 10, 15, 15, 15, 15, 20, 5, 10, 10, 10, 10),
		polygon(0xffffff, 10, 10, 15, 15, 15, 15, 20, 5, 10, 10, 10, 10),
	)
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	s := d.ent.String()
	if d.count != 7 || d.warnings[d.lang.tr(msgDegenerateFill)] != 3 ||
		!strings.Contains(s, " 93\r\n3\r\n") || !strings.Contains(s, " 91\r\n4\r\n") {
		t.Fatal("expected five outlines, a three-point hatch and a closed four-point mask")
	}
}

func TestDXFCollapsedCircleAndShortArc(t *testing.T) {
	oval := func(end float32, coords ...float32) []byte {
		head := fixtureHeader(1)
		head[2] = 0
		copy(head[15:], fixtureInt(255))
		return fixtureJoin(head, fixtureInt(len(coords)/2-1), fixtureFloats(coords...),
			fixtureFloats(100, 100, 0, end), make([]byte, 31))
	}
	d := testDrawing(t, oval(0, 120, 100, 120, 100, 120, 100),
		oval(3.14, 120, 100, 80, 100), oval(0, 120, 100, 100, 120, 80, 100, 100, 80))
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	s := d.ent.String()
	if d.count != 3 || strings.Count(s, "\r\nCIRCLE\r\n") != 1 ||
		strings.Count(s, "\r\nHATCH\r\n") != 1 || !strings.Contains(s, "\r\nLWPOLYLINE\r\n") {
		t.Fatal("collapsed points became a phantom circle, or the short arc acquired a fill")
	}
}
