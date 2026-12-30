package converter

import (
	"bytes"
	"testing"
)

func compatGroup(children ...[]byte) []byte {
	return fixtureJoin([]byte{6}, fixtureInt(len(children)-1), fixtureJoin(children...))
}

// A single-child group's type and last index also spell UTF-16 length 6.
// Its empty subgroup and the first few footer bytes look like six printable
// UTF-16 units. They must stay with the group, not the preceding label.
func TestCompatLiteralBeforeSmallGroup(t *testing.T) {
	const text = "A<1>"
	group := compatGroup(compatGroup())
	for _, footer := range []int{102, 104} {
		for _, label := range [][]byte{fixtureLabel(3, text), compatGroup(fixtureLabel(3, text))} {
			pages := fixtureParse(t, fixtureFile(fixtureSheet("A", footer, label, group)))
			items := pages[0].Items
			first := items[0]
			if first.Kind == 6 {
				first = first.Kids[0]
			}
			if first.Lines[0] != text || len(items[1].Kids) != 1 || items[1].Kids[0].Kind != 6 {
				t.Fatal("literal consumed a group")
			}
		}
	}
}

func compatPart(child, tag, value []byte, flags [4]byte, name string) []byte {
	return fixtureJoin([]byte{7}, fixtureInt(0), child, tag[1:], value[1:], flags[:],
		fixtureText(name), fixtureText("K"), fixtureInt(1), make([]byte, 13+4*4+10))
}

func TestCompatComponentValue(t *testing.T) {
	// The four flags immediately after a literal value can also encode
	// a zero-length string or a one-character string.
	for _, flags := range [][4]byte{{}, {1, 0, 0, 0}, {0, 0, 1, 1}} {
		for _, tc := range []struct {
			source   string
			expanded []byte
			want     string
		}{
			{"A<2>", nil, "A<2>"},
			{"<VALUE>", fixtureText(""), ""},
			{"<VALUE>", fixtureText("Ж"), "Ж"},
			{"<VALUE>", fixtureText("Ток 🔧"), "Ток 🔧"},
		} {
			tag := fixtureJoin(fixtureLabel(3, "<ID>"), fixtureText("R2"))
			value := fixtureJoin(fixtureLabel(3, tc.source), tc.expanded)
			part := compatPart(fixtureLine(), tag, value, flags, "A long library name for a relay component")
			for _, page := range [][]byte{fixtureSheet("A", 102, part), fixtureSheet("B", 104, compatGroup(part), fixtureLine())} {
				s := fixtureParse(t, fixtureFile(page))[0]
				p := s.Items[0]
				if p.Kind == 6 {
					p = p.Kids[0]
				}
				if p.Title != "R2" || p.Kids[1].Hidden != (flags[3] == 0) || p.Kids[2].Hidden != (flags[2] == 0) || p.Kids[2].Lines[0] != tc.want {
					t.Fatalf("component fields changed for %q, flags %v", tc.want, flags)
				}
			}
		}
	}
}

func TestCompatLiteralBeforeImplicitDesignator(t *testing.T) {
	// A zero-width text header starts with four zeros in the implicit
	// designator field, just like an empty resolved string.
	tag := fixtureJoin(fixtureLabel(3, "<ID>"), fixtureText("K1"))
	clear(tag[1:5])
	for _, tc := range []struct {
		extra []byte
		want  string
	}{
		{nil, "X<Y>"}, {fixtureText(""), ""}, {fixtureText("A"), "A"},
	} {
		child := compatGroup(fixtureJoin(fixtureLabel(3, "X<Y>"), tc.extra))
		part := compatPart(child, tag, fixtureLabel(3, "12 V"), [4]byte{0, 0, 1, 1}, "Relay")
		s := fixtureParse(t, fixtureFile(fixtureSheet("A", 102, part)))[0]
		p := s.Items[0]
		if p.Title != "K1" || p.Kids[0].Kids[0].Lines[0] != tc.want || p.Kids[2].Lines[0] != "12 V" {
			t.Fatal("implicit designator changed")
		}
	}
}

func TestCompatMalformedResolvedUTF16(t *testing.T) {
	for _, bad := range [][]byte{{0, 0xd8}, {0, 0xdc}, {0, 0xd8, 'A', 0}} {
		label := fixtureJoin(fixtureLabel(3, "<VALUE>"), fixtureInt(len(bad)/2), bad)
		fixtureReject(t, fixtureFile(fixtureSheet("A", 102, label, compatGroup())))
	}
}

func TestCompatAmbiguousNextPage(t *testing.T) {
	// At a two-byte shift, the high half of the object count looks like
	// type 1. Both sets of dimensions and counts pass the basic checks.
	second := limitSheet(1, 1, 1)
	copy(second[28:], fixtureInt(65536))
	second = fixtureJoin(second[:32], bytes.Repeat(compatGroup(), 65537), second[len(second)-102:])
	first := fixtureSheet("A", 104)
	ss := fixtureParse(t, fixtureFile(first, second))
	if ss[0].Footer != 104 || len(ss[1].Items) != 65537 || ss[1].W != 1 || ss[1].H != 1 {
		t.Fatal("misaligned second page")
	}
}

// With a 1 in the last footer word the same sheet can look like one
// with a one-unit NUL name if read two bytes early.
func TestCompatFooterWithNonzeroLastWord(t *testing.T) {
	first := fixtureSheet("A", 104)
	first[len(first)-2] = 1
	ss := fixtureParse(t, fixtureFile(first, fixtureSheet("", 102, fixtureLine())))
	if ss[0].Footer != 104 || ss[1].Name != "" {
		t.Fatalf("footer %d, unexpected sheet name %q", ss[0].Footer, ss[1].Name)
	}
}

func TestCompatMixedResolvedLabels(t *testing.T) {
	for _, want := range []string{"", "X", "Я", "🔧", "123456", "1234567", "2 + 3 < 6"} {
		resolved := fixtureJoin(fixtureLabel(3, "<VALUE>"), fixtureText(want))
		row := compatGroup(resolved, compatGroup(compatGroup()), fixtureLabel(3, "X < Y > Z"))
		ss := fixtureParse(t, fixtureFile(fixtureSheet("A", 104, row, fixtureLine()), fixtureSheet("B", 102)))
		children := ss[0].Items[0].Kids
		if children[0].Lines[0] != want || children[2].Lines[0] != "X < Y > Z" || ss[0].Items[1].Kind != 4 {
			t.Fatalf("lost mixed text for %q", want)
		}
	}
}
