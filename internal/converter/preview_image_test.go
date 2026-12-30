package converter

import (
	"bytes"
	"encoding/base64"
	"encoding/xml"
	"image/color"
	"image/png"
	"io"
	"strings"
	"testing"
)

func previewRaster(t *testing.T, box, bmp []byte) []byte {
	t.Helper()
	compressed := fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp))
	return fixtureJoin(fixtureHeader(9), box, compressed, make([]byte, 4))
}

func TestPreviewBMPPlacement(t *testing.T) {
	const label = "R1 <контакт> & сигнал > 0"
	// Shifted, rotated and skewed corners. Each image maps a unit square
	// from its top left, even when BMP rows start at the bottom.
	box := fixtureFloats(100, 120, 300, 220, 280, 270, 80, 170)
	bottomUp := bitmapFixture(24, 0, 2, 2, 0, make([]byte, 16))
	topDown := bitmapFixture(24, 0, 2, -2, 0, make([]byte, 16))
	d := testDrawing(t, previewRaster(t, box, bottomUp), fixtureLabel(3, label), previewRaster(t, box, topDown))
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	var budget previewImageBudget
	svg, skipped := d.previewWithImages(maxPreviewBytes, &budget)
	if skipped != 0 || budget.count != 2 || budget.pixels != 8 || budget.bytes != len(bottomUp)+len(topDown) {
		t.Fatalf("embedded %+v skipped %d", budget, skipped)
	}
	var doc struct {
		Images []struct {
			Href   string `xml:"href,attr"`
			Matrix string `xml:"transform,attr"`
		} `xml:"image"`
		Text []string `xml:"text"`
	}
	if err := xml.Unmarshal([]byte(svg), &doc); err != nil {
		t.Fatal(err)
	}
	if len(doc.Images) != 2 || len(doc.Text) != 1 || doc.Text[0] != label || strings.Contains(svg, "<контакт>") {
		t.Fatalf("incorrect image or text nodes: %s", svg)
	}
	for i, bmp := range [][]byte{bottomUp, topDown} {
		im := doc.Images[i]
		if im.Matrix != "matrix(20 10 -2 5 10 12)" || im.Href != "data:image/bmp;base64,"+base64.StdEncoding.EncodeToString(bmp) {
			t.Errorf("image %d has wrong placement or pixels: %+v", i, im)
		}
	}
	if strings.Contains(svg, "<path") {
		t.Error("an embedded image retained the outline of its placeholder")
	}
	if strings.Index(svg, "<image") > strings.Index(svg, "<text") || strings.LastIndex(svg, "<image") < strings.Index(svg, "<text") {
		t.Error("image stacking order changed")
	}
}

func TestPreviewBMPBudget(t *testing.T) {
	bmp := fixturePixel()
	d := testDrawing(t, previewRaster(t, fixtureBox(), bmp), fixtureLine())
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	full := d.previewSVG(maxPreviewBytes)
	for _, tc := range []struct {
		budget previewImageBudget
		limit  int
	}{
		{previewImageBudget{count: maxPreviewImages}, maxPreviewBytes},
		{previewImageBudget{pixels: maxPreviewPixels}, maxPreviewBytes},
		{previewImageBudget{bytes: maxPreviewImageBytes - len(bmp) + 1}, maxPreviewBytes},
		{previewImageBudget{}, len(full) - 1},
	} {
		initial := tc.budget
		svg, skipped := d.previewWithImages(tc.limit, &tc.budget)
		if skipped != 1 || tc.budget != initial || strings.Contains(svg, "<image") || !strings.Contains(svg, "#936029") || !strings.Contains(svg, "#123456") || len(svg) > tc.limit {
			t.Fatalf("failed to keep frame and vectors for %+v: %s", tc, svg)
		}
	}
	budget := previewImageBudget{count: maxPreviewImages - 1, pixels: maxPreviewPixels - 1, bytes: maxPreviewImageBytes - len(bmp)}
	if svg, n := d.previewWithImages(len(full), &budget); svg != full || n != 0 {
		t.Error("rejected exact budget")
	}
	if svg, n := d.previewWithImages(maxPreviewBytes, &budget); n != 1 || strings.Contains(svg, "<image") {
		t.Error("budget not shared between sheets")
	}
}

func TestPreviewBMPVariants(t *testing.T) {
	for _, depth := range []int{1, 4, 8, 16, 24, 32} {
		colors := 0
		if depth <= 8 {
			colors = 1 << depth
		}
		if previewPixels(bitmapFixture(depth, 0, 1, 1, colors, make([]byte, 4))) != 1 {
			t.Errorf("rejected %d bpp", depth)
		}
	}
	rle := bitmapFixture(8, 1, 3, 1, 2, []byte{3, 1, 0, 1})
	missing := previewRaster(t, fixtureBox(), rle)
	d := testDrawing(t, missing, previewRaster(t, fixtureBox(), fixturePixel()), missing)
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	svg, skipped := d.previewWithImages(maxPreviewBytes, &previewImageBudget{})
	before, after, found := strings.Cut(svg, "<image")
	if skipped != 2 || !found || strings.Contains(after, "<image") ||
		strings.Count(before, "#936029") != 1 || strings.Count(after, "#936029") != 1 {
		t.Fatalf("unexpected mixed preview: %s", svg)
	}
	for i, bmp := range [][]byte{nil, fixturePixel()[:57], rle, bitmapFixture(1, 0, maxPreviewDimension+1, 1, 2, make([]byte, maxPreviewDimension/8+4)), bitmapFixture(24, 0, 1, 1, 0, make([]byte, 8))} {
		if previewPixels(bmp) != 0 {
			t.Errorf("accepted unsupported BMP %d", i)
		}
	}
}

func TestPreviewPNGThumbnail(t *testing.T) {
	const w, h = 1600, 20
	for _, depth := range []int{24, 32} {
		for _, height := range []int{h, -h} {
			step := depth / 8
			data := make([]byte, w*h*step)
			for y := 0; y < h; y++ {
				row := y
				if height > 0 {
					row = h - 1 - y
				}
				for x := 0; x < w; x++ {
					i := (row*w + x) * step
					if y < h/2 {
						data[i+1+x%2] = 255 // Alternate red and green.
					} else {
						data[i] = 255 // Blue bottom, even with reserved X=0.
					}
				}
			}
			bmp := bitmapFixture(depth, 0, w, height, 0, data)
			d := testDrawing(t, previewRaster(t, fixtureBox(), bmp))
			if err := d.emit(io.Discard); err != nil {
				t.Fatal(err)
			}
			budget := previewImageBudget{work: maxThumbnailWork - w*h}
			svg, skipped := d.previewWithImages(maxPreviewBytes, &budget)
			_, payload, found := strings.Cut(svg, "data:image/png;base64,")
			if skipped != 0 || !found || budget.pixels != 800*10 || strings.Contains(svg, "#936029") {
				t.Fatalf("expected 800x10 PNG, budget %+v", budget)
			}
			payload, _, _ = strings.Cut(payload, "\"")
			raw, err := base64.StdEncoding.DecodeString(payload)
			if err != nil || len(raw) != budget.bytes || len(raw) > maxThumbnailBytes {
				t.Fatalf("encoded size %d, budget %+v, error %v", len(raw), budget, err)
			}
			im, err := png.Decode(bytes.NewReader(raw))
			if err != nil {
				t.Fatal(err)
			}
			if im.Bounds().Dx() != 800 || im.Bounds().Dy() != 10 || im.At(0, 0) != (color.RGBA{128, 128, 0, 255}) || im.At(799, 9) != (color.RGBA{0, 0, 255, 255}) {
				t.Fatalf("unexpected RGB averaging or orientation, depth %d, height %d", depth, height)
			}
			if _, n := d.previewWithImages(maxPreviewBytes, &budget); n != 1 {
				t.Error("source work limit exceeded")
			}
			for _, src := range d.bitmaps {
				if !bytes.Equal(src, bmp) {
					t.Error("preview changed original BMP")
				}
			}
		}
	}
}
