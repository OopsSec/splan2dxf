package converter

import (
	"regexp"
	"strconv"
	"strings"
	"unicode"
)

// A reference such as R12 or РП8 has a simple prefix. Contact numbers,
// package sections and hierarchical names must be checked individually.
var numberedReference = regexp.MustCompile(`^(\p{L}+)\p{Nd}+$`)

type countLabels struct {
	sheet, prefix, quantity, references string
	hidden, unusual, missing, uncertain string
}

func countsLanguage(lang string) countLabels {
	switch lang {
	case "ru":
		return countLabels{
			"Количество", "Префикс", "Количество", "Обозначения",
			"Скрытые поля", "Уточните обозначение", "Нет значения", "Уточните значение",
		}
	case "de":
		return countLabels{
			"Anzahl", "Präfix", "Anzahl", "Kennzeichen",
			"Ausgeblendete Felder", "Kennzeichen prüfen", "Wert fehlt", "Wert prüfen",
		}
	default:
		return countLabels{
			"Counts", "Prefix", "Quantity", "References",
			"Hidden fields", "Check reference", "Missing value", "Check value",
		}
	}
}

func countReview(row []string, prefix string, labels countLabels) string {
	value := strings.TrimSpace(row[3])
	switch {
	case row[6] != "":
		return row[6] // Missing or duplicate reference. Never count the first copy either.
	case row[5] != "":
		return labels.hidden
	case prefix == "":
		return labels.unusual
	case value == "":
		return labels.missing
	case strings.Contains(value, "?") || strings.HasPrefix(value, "=") || splVariable.MatchString(value):
		return labels.uncertain
	case strings.IndexFunc(value, func(r rune) bool { return unicode.IsLetter(r) || unicode.IsDigit(r) }) < 0:
		return labels.uncertain
	}
	switch strings.ToUpper(value) {
	case "DNP", "DNF", "DNI", "N/A", "TBD", "TBC", "NC":
		return labels.uncertain
	}
	return ""
}

// Counts describe matching records, not interchangeable parts. Sheet numbers
// distinguish variants, even when two sheets have the same name. The key is
// literal: changing case or converting units could change a part's identity.
func componentCounts(detail [][]string, labels countLabels) [][]string {
	head := detail[0]
	rows := [][]string{{head[0], labels.prefix, head[3], labels.quantity, labels.references, head[6]}}
	type key struct{ sheet, prefix, value string }
	type group struct {
		index, units int
		refs         []string
	}
	const sep = ", "
	open := make(map[key]*group)
	finish := func(g *group) {
		rows[g.index][3] = strconv.Itoa(len(g.refs))
		rows[g.index][4] = strings.Join(g.refs, sep)
	}
	for _, row := range detail[1:] {
		sheet, ref, value := row[0], row[2], row[3]
		prefix := ""
		if match := numberedReference.FindStringSubmatch(ref); match != nil {
			prefix = match[1]
		}
		if review := countReview(row, prefix, labels); review != "" {
			rows = append(rows, []string{sheet, prefix, value, "", ref, review})
			continue
		}
		k := key{sheet, prefix, value}
		n := workbookUnits(ref)
		g := open[k]
		// Split before a whole reference. Each row counts only its own
		// references, so summing the quantity column is still accurate.
		if g == nil || g.units+len(sep)+n > partsXLSXUnits {
			if g != nil {
				finish(g)
			}
			g = &group{index: len(rows)}
			open[k] = g
			rows = append(rows, []string{sheet, prefix, value, "", "", ""})
		}
		if len(g.refs) > 0 {
			g.units += len(sep)
		}
		g.refs = append(g.refs, ref)
		g.units += n
	}
	for _, g := range open {
		finish(g)
	}
	return rows
}
