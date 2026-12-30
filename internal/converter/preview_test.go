package converter

import (
	"bytes"
	"encoding/xml"
	"io"
	"strings"
	"testing"
)

// Use a separate XML reader to verify that drawing text cannot create elements
// or resource URLs, and that DXF escapes round-trip to the original label.
func TestPreviewLiteralAndGeometry(t *testing.T) {
	label := "Ключ Ω <line/> & \"quote\" ^2 %% SP_ARIAL_0 SP_DASH"
	d := testDrawing(t, fixtureLine(), fixtureLabel(3, label))
	d.libreCAD = true
	var out bytes.Buffer
	if err := d.emit(&out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), "SP_ARIAL_0 SP_DASH") || strings.Contains(out.String(), "  2\r\nSP_ARIAL_0\r\n") {
		t.Fatal("style replacement affected literal text or missed definition")
	}
	svg := d.previewSVG(maxPreviewBytes)
	if !strings.Contains(svg, `M-0.45 2.5 L103 107`) || !strings.Contains(svg, `stroke="#123456"`) {
		t.Fatal(svg)
	}
	decoder := xml.NewDecoder(strings.NewReader(svg))
	var got string
	for {
		token, err := decoder.Token()
		if err == io.EOF {
			break
		}
		if err != nil {
			t.Fatal(err)
		}
		switch v := token.(type) {
		case xml.StartElement:
			switch v.Name.Local {
			case "text", "path", "rect", "svg", "circle":
			default:
				t.Fatalf("unexpected element %s", v.Name.Local)
			}
		case xml.CharData:
			got += string(v)
		}
	}
	if got != label {
		t.Fatalf("got %q, want %q", got, label)
	}
	if d.previewSVG(len(svg)-1) != "" || d.previewSVG(len(svg)) != svg {
		t.Fatal("preview limit off by one")
	}
}

func TestPreviewOptionalAndHidden(t *testing.T) {
	d := testDrawing(t, fixtureLabel(3, "INVISIBLE"))
	d.sheet.Items[0].Hidden = true
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(d.ent.String(), "INVISIBLE") {
		t.Fatal("hidden text missing from DXF")
	}
	if svg := d.previewSVG(maxPreviewBytes); svg == "" || strings.Contains(svg, "INVISIBLE") {
		t.Fatal("hidden layer visible")
	}
	d.count = maxPreviewEntities + 1
	if d.previewSVG(maxPreviewBytes) != "" {
		t.Fatal("preview must skip excessive entity counts")
	}
	d.count = 1
	d.ent.Reset()
	d.ent.put(0, "UNSUPPORTED")
	if d.previewSVG(maxPreviewBytes) != "" {
		t.Fatal("unexpected partial preview")
	}
}
