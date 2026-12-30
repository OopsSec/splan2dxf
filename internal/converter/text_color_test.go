package converter

import (
	"encoding/binary"
	"io"
	"strings"
	"testing"
)

func TestSystemWindowTextAndLiteralBGR(t *testing.T) {
	for _, tc := range []struct {
		attr      uint32
		tag, fill string
	}{
		{0x80000008, " 62\r\n7\r\n", "#000000"},
		{0xff000008, " 62\r\n7\r\n", "#000000"},
		{0x00000008, "420\r\n524288\r\n", "#080000"},
		{0x00000000, "420\r\n1193046\r\n", "#123456"}, // inherit the fixture's header color
		{0x00800008, "420\r\n524416\r\n", "#080080"},
	} {
		d := testDrawing(t, fixtureLabel(3, "Label"))
		binary.LittleEndian.PutUint32(d.sheet.Items[0].Raw[11:15], 0xff)
		binary.LittleEndian.PutUint32(d.sheet.Items[0].Attr[1:5], tc.attr)
		if err := d.emit(io.Discard); err != nil {
			t.Fatal(err)
		}
		tags := d.ent.String()
		if !strings.Contains(tags, "\r\n"+tc.tag) || (tc.fill == "#000000" && strings.Contains(tags, "\r\n420\r\n")) {
			t.Errorf("color %#x gave incorrect DXF tags: %q", tc.attr, tags)
		}
		if !strings.Contains(d.previewSVG(maxPreviewBytes), `fill="`+tc.fill+`">Label</text>`) {
			t.Errorf("color %#x did not produce %s", tc.attr, tc.fill)
		}
	}
}
