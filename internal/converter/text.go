package converter

import (
	"strings"
	"unicode"
	"unicode/utf8"
)

func measure(ch rune) float64 {
	switch {
	case unicode.Is(unicode.Mn, ch), unicode.Is(unicode.Me, ch), unicode.Is(unicode.Bidi_Control, ch),
		ch == 0x200b, ch == 0x200c, ch == 0x200d, ch == 0x2060, ch == 0xfeff:
		return 0
	// Keep accented variants of the narrow and wide letters in the same
	// width class as their base. Do not normalize the exported text.
	case strings.ContainsRune("1iIlÌÍÎÏìíîïĨĩĪīĬĭĮįİĺļľǏǐȈȉȊȋḬḭḮḯḷḹḻḽỈỉỊị .,:;\u037e!|'", ch):
		return .281
	case strings.ContainsRune("MWЖШЩЮФŴӁӜḾṀṂẀẂẄẆẈ", ch):
		return .60
	case strings.ContainsRune("()-/", ch):
		return .31
	case unicode.IsLower(ch):
		return .37
	}
	return .425
}

// AcDbText::setTextString documents a 256-byte maximum. Keep both the
// UTF-8 group 1 value and its UTF-16 representation below that threshold,
// including control escapes. Spans remain editable on one FIT baseline.
const textTagBytes = 250

var escapeLabel = strings.NewReplacer("^", "^ ", "%%", "%%%%%%")

// Keep Korean leading, medial and trailing jamo with their syllable.
// A precomposed syllable with no final consonant has index 0 modulo 28.
func joinsHangul(a, b rune) bool {
	if a < 0x1100 || b < 0x1100 {
		return false
	}
	l := func(c rune) bool { return 0x1100 <= c && c <= 0x115f || 0xa960 <= c && c <= 0xa97c }
	v := func(c rune) bool { return 0x1160 <= c && c <= 0x11a7 || 0xd7b0 <= c && c <= 0xd7c6 }
	t := func(c rune) bool { return 0x11a8 <= c && c <= 0x11ff || 0xd7cb <= c && c <= 0xd7fb }
	syllable := func(c rune) bool { return 0xac00 <= c && c <= 0xd7a3 }
	switch {
	case l(a):
		return l(b) || v(b) || syllable(b)
	case v(a) || syllable(a) && (a-0xac00)%28 == 0:
		return v(b) || t(b)
	case t(a) || syllable(a):
		return t(b)
	}
	return false
}

// Common viramas followed immediately by a letter (Unicode 15.1 InCB Linker).
func joinsVirama(a, b rune) bool {
	switch a {
	case 0x094d, 0x09cd, 0x0acd, 0x0b4d, 0x0c4d, 0x0d4d:
		return unicode.IsLetter(b)
	}
	return false
}

func textSpans(s string) []string {
	var spans []string
	start, bytes8, bytes16 := 0, 0, 0
	cluster, prefix8, prefix16 := 0, 0, 0
	var prev rune
	oddRegional := false
	for i, ch := range s {
		n8, n16 := utf8.RuneLen(ch), 2
		switch {
		case ch > 0xffff:
			n16 = 4
		case ch == '^':
			n8, n16 = 2, 4
		case ch == '%' && ((i > 0 && s[i-1] == '%') || (i+1 < len(s) && s[i+1] == '%')):
			// A literal percent pair is represented by six percent signs.
			n8, n16 = 3, 6
		}
		// Prefer boundaries between common clusters. Regional indicators
		// form pairs, so consecutive flags can still split between flags.
		regional := unicode.Is(unicode.Regional_Indicator, ch)
		joined := unicode.IsMark(ch) || unicode.Is(unicode.Other_Grapheme_Extend, ch) ||
			unicode.Is(unicode.Prepended_Concatenation_Mark, prev) || joinsHangul(prev, ch) ||
			joinsVirama(prev, ch) || joinsAdvance(prev, ch) || regional && oddRegional || ch == 0x200d ||
			prev == 0x200d || prev == '^' || ch >= 0x1f3fb && ch <= 0x1f3ff
		oddRegional = regional && !oddRegional
		if !joined {
			cluster, prefix8, prefix16 = i, bytes8, bytes16
		}
		if bytes8+n8 > textTagBytes || bytes16+n16 > textTagBytes {
			if cluster <= start || bytes8-prefix8+n8 > textTagBytes || bytes16-prefix16+n16 > textTagBytes {
				cluster, prefix8, prefix16 = i, bytes8, bytes16
			}
			spans = append(spans, s[start:cluster])
			start, bytes8, bytes16 = cluster, bytes8-prefix8, bytes16-prefix16
			prefix8, prefix16 = 0, 0
		}
		bytes8 += n8
		bytes16 += n16
		prev = ch
	}
	return append(spans, s[start:])
}

// In some canonical decompositions two spacing components together
// represent one letter or sign. Only combine the specific pairs, since
// other Mc marks (such as Devanagari vowel sign AA) need their own space.
// Derived from UnicodeData 17.0 canonical pairs and their NFD spellings.
func joinsAdvance(a, b rune) bool {
	if a < 0x09c7 || b < 0x09be {
		return false
	}
	switch b {
	case 0x09be, 0x09d7:
		return a == 0x09c7
	case 0x0b3e, 0x0b57:
		return a == 0x0b47
	case 0x0bd7:
		return a == 0x0b92 || a == 0x0bc6
	case 0x0bbe:
		return a == 0x0bc6 || a == 0x0bc7
	case 0x0cd5:
		return a == 0x0cc2 || a == 0x0cca
	case 0x0d3e, 0x0d57:
		return a == 0x0d46 || a == 0x0d47 && b == 0x0d3e
	case 0x0dcf, 0x0ddf:
		return a == 0x0dd9
	case 0x1b35:
		return strings.ContainsRune("\u1b05\u1b07\u1b09\u1b0b\u1b0d\u1b11\u1b3e\u1b3f", a)
	case 0x1133e, 0x11357:
		return a == 0x11347
	case 0x113b8:
		return a == 0x113c2
	case 0x113c2:
		return a == 0x1138b || a == 0x113c2
	case 0x113c9:
		return a == 0x11382 || a == 0x11390 || a == 0x113c2
	case 0x114b0, 0x114bd:
		return a == 0x114b9
	case 0x115af:
		return a == 0x115b8 || a == 0x115b9
	case 0x11930:
		return a == 0x11935
	case 0x16d67:
		return a == 0x16d63 || a == 0x16d67 || a == 0x16d69
	case 0x1d165:
		return a == 0x1d157 || a == 0x1d158 || a == 0x1d1b9 || a == 0x1d1ba
	case 0x1d16e, 0x1d16f, 0x1d170, 0x1d171, 0x1d172:
		return a == 0x1d165 || a == 0x1d15f || b <= 0x1d16f && (a == 0x1d1bb || a == 0x1d1bc)
	}
	return false
}

func textWidth(s string) (units float64) {
	var prev rune
	for _, ch := range s {
		if !joinsHangul(prev, ch) && !joinsAdvance(prev, ch) {
			units += measure(ch)
		}
		prev = ch
	}
	// An isolated mark (or part of an oversized cluster) still needs a
	// non-degenerate FIT baseline. Preserve its contents verbatim.
	if units == 0 && s != "" {
		return .425
	}
	return units
}
