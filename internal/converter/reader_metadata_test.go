package converter

import (
	"math"
	"strings"
	"testing"
)

// Vary one editor setting at a time. These records are synthetic, without
// user drawings or a dependency on any other sPlan reader.
func metadataProject(variables []string, sheets ...[]byte) []byte {
	b := fixtureFile(sheets...)
	fields := [][]byte{b[:11], fixtureInt(len(variables))}
	for _, variable := range variables {
		fields = append(fields, fixtureText(variable))
	}
	return fixtureJoin(append(fields, b[15:])...)
}

func metadataSheet(name, description string, y, x []float32, items ...[]byte) []byte {
	b := fixtureSheet(name, 102, items...)
	return fixtureJoin(b[:len(b)-102], fixtureInt(len(y)-1), fixtureFloats(y...),
		fixtureInt(len(x)-1), fixtureFloats(x...), make([]byte, 20), fixtureText(description), make([]byte, 70))
}

func TestSPLSheetMetadata(t *testing.T) {
	// The first sheet ends with a resolved label. The second has guides
	// without any drawing objects. The last sheet has an empty name.
	label := fixtureJoin(fixtureLabel(3, "<ID>"), fixtureText("R1"))
	desc := strings.Repeat("Фаза 🔧", 60)
	a := metadataSheet("Питание", desc, []float32{-2.5, 10}, []float32{0}, label)
	b := metadataSheet("Резерв", "Я", []float32{0}, nil)
	c := metadataSheet("", "Ввод", nil, []float32{1.75}, fixtureLine())
	raw := metadataProject([]string{"Имя=🔧", "", "ID=R1"}, a, b, c)
	s := fixtureParse(t, raw)
	if len(s) != 3 || s[0].Name != "Питание" || s[1].Name != "Резерв" || s[2].Name != "" {
		t.Fatal("metadata changed the sheet boundaries")
	}
	if s[0].Footer != 102+12+len(fixtureText(desc))-4 || s[1].Footer != 108 || s[2].Footer != 114 {
		t.Fatalf("unexpected footer sizes: %d %d %d", s[0].Footer, s[1].Footer, s[2].Footer)
	}
	if len(s[0].Items) != 1 || s[0].Items[0].Lines[0] != "R1" || len(s[1].Items) != 0 ||
		len(s[2].Items) != 1 || s[2].Items[0].Kind != 4 || raw[s[2].Items[0].Pos] != 4 {
		t.Fatal("an editor setting was treated as a drawing object")
	}
	for n := 0; n < len(raw); n++ {
		fixtureReject(t, raw[:n])
	}
}

func TestSPLGuidesNearOptionalText(t *testing.T) {
	for _, row := range []struct {
		extra []byte
		want  string
	}{{nil, "A<B>"}, {fixtureText(""), ""}, {fixtureText("VD1"), "VD1"}} {
		last := compatGroup(fixtureJoin(fixtureLabel(3, "A<B>"), row.extra))
		for _, y := range [][]float32{{0}, {30.5}, {0, 60}} {
			page := metadataSheet("A", "", y, nil, last)
			for _, raw := range [][]byte{fixtureFile(page), fixtureFile(page, fixtureSheet("B", 102))} {
				s := fixtureParse(t, raw)
				if got := s[0].Items[0].Kids[0].Lines[0]; got != row.want {
					t.Fatalf("guides %v: got %q, want %q", y, got, row.want)
				}
			}
		}
	}
}

func TestSPLInvalidMetadata(t *testing.T) {
	plain := fixtureFile(fixtureSheet("", 102))
	at := len(plain) - 102
	for _, n := range []int{-2, splMaxObjects, math.MaxInt32} {
		for _, offset := range []int{at, at + 4} {
			b := append([]byte(nil), plain...)
			copy(b[offset:], fixtureInt(n))
			fixtureReject(t, b)
		}
	}
	for _, n := range []int{-1, splMaxObjects + 1, math.MaxInt32} {
		b := append([]byte(nil), plain...)
		copy(b[11:], fixtureInt(n))
		fixtureReject(t, b)
	}
	for _, n := range []int{-1, 1, splMaxUnits + 1, math.MaxInt32} {
		b := append([]byte(nil), plain...)
		copy(b[at+28:], fixtureInt(n))
		fixtureReject(t, b)
	}
	for _, v := range []float32{float32(math.Inf(-1)), float32(math.NaN()), 1e9} {
		expectLimitError(t, fixtureFile(metadataSheet("A", "", nil, []float32{v})), msgCoordinate)
	}
	bad := fixtureJoin(fixtureInt(1), []byte{0, 0xd8})
	fixtureReject(t, fixtureJoin(plain[:11], fixtureInt(1), bad, plain[15:]))
	fixtureReject(t, fixtureJoin(plain[:at+28], bad, plain[at+32:]))
	// A declared description must have precisely its stated length, even if
	// another two bytes would be accepted as padding on the old blank form.
	withDesc := fixtureFile(metadataSheet("A", "Я", nil, nil))
	fixtureReject(t, append(withDesc, 0, 0))
}

func TestSPLMetadataDecodeBudget(t *testing.T) {
	b := metadataProject([]string{"X=1"}, metadataSheet("", "🔧", nil, nil))
	// "Образец" in the fixture header, the variable, then two UTF-16 units.
	const budget = (7 + 3 + 2) * 3
	if _, err := english.parseWithLimits(b, splMaxInput, 1, budget); err != nil {
		t.Fatal(err)
	}
	if s, err := english.parseWithLimits(b, splMaxInput, 1, budget-1); err == nil || s != nil {
		t.Fatal("ignored metadata decode budget")
	}
}
