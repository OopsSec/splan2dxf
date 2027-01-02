package converter

import (
	"bytes"
	"encoding/xml"
	"io"
	"sort"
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

func TestPreviewReferences(t *testing.T) {
	// Ordinary captions and component values may say K8 too. Only the
	// visible component tag should be navigable, even after a split label.
	render := func(track bool) (string, string, *previewLabels) {
		d := testDrawing(t, fixtureLabel(3, "K8"), fixtureLabel(3, strings.Repeat("a", 300)),
			fixturePart(), fixturePart(), fixturePart(), fixturePart())
		for i, ref := range []string{"hidden", "K8", "R8", "R8"} {
			kids := d.sheet.Items[2+i].Kids
			id, value := kids[len(kids)-2], kids[len(kids)-1]
			id.Lines = []string{ref}
			id.Hidden = i == 0
			value.Lines = []string{"K8"}
			value.Hidden = i != 0
		}
		if track {
			d.previewLabels = &previewLabels{}
		}
		if err := d.emit(io.Discard); err != nil {
			t.Fatal(err)
		}
		// Skip the header, which contains fresh timestamps and GUIDs.
		records := d.ent.String() + d.objects.String() + d.groups.String()
		return records, d.previewSVG(maxPreviewBytes), d.previewLabels
	}
	dxf, svg, labels := render(true)
	if plainDXF, plainSVG, _ := render(false); dxf != plainDXF || svg != plainSVG {
		t.Fatal("navigation altered the drawing")
	}
	var doc struct {
		Text []string `xml:"text"`
	}
	if err := xml.Unmarshal([]byte(svg), &doc); err != nil {
		t.Fatal(err)
	}
	if len(labels.refs) != 3 || labels.visible != len(doc.Text) || len(doc.Text) < 2 || doc.Text[1] != strings.Repeat("a", 300) {
		t.Fatalf("unexpected references %+v for %q", labels, doc.Text)
	}
	var positions []int
	for pos := range labels.refs {
		positions = append(positions, pos)
	}
	sort.Ints(positions)
	k, r1, r2 := labels.refs[positions[0]], labels.refs[positions[1]], labels.refs[positions[2]]
	if k < 4 || k >= r1 || r1 >= r2 || r2 >= len(doc.Text) || doc.Text[k] != "K8" ||
		doc.Text[r1] != "R8" || doc.Text[r2] != "R8" || strings.Count(strings.Join(doc.Text[:k], "|"), "K8") != 2 {
		t.Fatalf("unexpected positions %+v for %q", labels, doc.Text)
	}
}

func TestPreviewFieldPairs(t *testing.T) {
	d := testDrawing(t, fixtureLabel(3, "R1"),
		fixturePart(), fixturePart(), fixturePart(), fixturePart(), fixturePart(), fixturePart())
	for i, o := range d.sheet.Items[1:] {
		ref, value := o.Kids[len(o.Kids)-2], o.Kids[len(o.Kids)-1]
		ref.Hidden, value.Hidden = i == 1, i == 2
		ref.Lines, value.Lines = []string{"R1"}, []string{"330 Ω"}
		switch i {
		case 3:
			value.Lines = []string{strings.Repeat("X", 300)}
		case 4:
			// Too long to join. Its fragments must not shift the next pair.
			value.Lines = []string{strings.Repeat("漢", 2049)}
		case 5:
			value.Lines = []string{"470 Ω"}
		}
	}
	d.previewLabels = &previewLabels{}
	if err := d.emit(io.Discard); err != nil {
		t.Fatal(err)
	}
	var doc struct {
		Text []string `xml:"text"`
	}
	if err := xml.Unmarshal([]byte(d.previewSVG(maxPreviewBytes)), &doc); err != nil {
		t.Fatal(err)
	}
	pairs := d.previewLabels.pairs
	if len(pairs) != 3 {
		t.Fatalf("pairs %v for %q", pairs, doc.Text)
	}
	for j, want := range []string{"330 Ω", strings.Repeat("X", 300), "470 Ω"} {
		i := pairs[j]
		if i < 1 || i+1 >= len(doc.Text) || doc.Text[i] != "R1" || doc.Text[i+1] != want {
			t.Fatalf("pair %d at %d in %q", j, i, doc.Text)
		}
	}
}

func TestPreviewSplitLines(t *testing.T) {
	// Only pieces from the same source row can share a baseline. Include
	// control escapes across multiple boundaries and a hidden neighbour.
	for _, label := range []string{
		strings.Repeat("A", 123) + "XT1",
		strings.Repeat("%", 300) + " ^2 <тест> & 30%%",
		strings.Repeat("漢", 2048),
	} {
		d := testDrawing(t, fixtureLabel(3, "prefix"), fixtureLabel(3, "secret"), fixtureLabel(3, "suffix"))
		d.sheet.Items[1].Hidden = true
		d.sheet.Items[1].Lines = []string{strings.Repeat("secret", 31)}
		d.sheet.Items[0].Lines = []string{label, label}
		d.sheet.Items[0].Points = []Point{{100, 100}, {100, 300}, {150, 300}, {150, 100}}
		if err := d.emit(io.Discard); err != nil {
			t.Fatal(err)
		}
		if d.ntext != 2*len(textSpans(label))+3 {
			t.Fatalf("unexpected DXF TEXT count %d", d.ntext)
		}
		var doc struct {
			Text []struct {
				Value     string  `xml:",chardata"`
				Transform string  `xml:"transform,attr"`
				Width     float64 `xml:"textLength,attr"`
			} `xml:"text"`
		}
		svg := d.previewSVG(maxPreviewBytes)
		if err := xml.Unmarshal([]byte(svg), &doc); err != nil {
			t.Fatal(err)
		}
		if len(doc.Text) != 3 || doc.Text[2].Value != "suffix" {
			t.Fatalf("wrong source rows, got %d text nodes", len(doc.Text))
		}
		for _, row := range doc.Text[:2] {
			if row.Value != label || row.Width != 19.4 || row.Transform != "translate(13.5 10.3) rotate(-270) scale(1 -1)" {
				t.Fatalf("failed to restore rotated, mirrored text (%d bytes, %s, %.4f)", len(row.Value), row.Transform, row.Width)
			}
		}
		if d.previewSVG(len(svg)-1) != "" || d.previewSVG(len(svg)) != svg {
			t.Fatal("joined text bypassed preview limit")
		}
	}
}
