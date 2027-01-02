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

// Keep the first reason on the count sheet. The viewer can also show
// independent problems, but never infer a missing value from a hidden one.
func reviewReasons(row []string, prefix string, labels countLabels, refColumn string) []string {
	var reasons []string
	if row[6] != "" {
		reasons = append(reasons, row[6]) // Missing or duplicate reference.
	}
	if row[5] != "" {
		reasons = append(reasons, labels.hidden)
	}
	if prefix == "" && strings.TrimSpace(row[2]) != "" {
		reasons = append(reasons, labels.unusual)
	}
	// componentRow lists the names of omitted fields. A visible value
	// either has no omissions or only the reference column was omitted.
	if row[5] == "" || row[5] == refColumn {
		if issue := valueReview(strings.TrimSpace(row[3]), labels); issue != "" {
			reasons = append(reasons, issue)
		}
	}
	return reasons
}

func valueReview(value string, labels countLabels) string {
	switch {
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

// Browser metadata follows the same grouping and splitting as the workbook.
// tags and targets omit their respective header rows. Neither the workbook
// nor the CSV includes this navigation metadata.
type sourceTag struct{ pos, repeat, group int }
type listingTarget struct {
	Positions []int `json:"positions"`
	Repeat    int   `json:"repeat,omitempty"`
	Group     int   `json:"group,omitempty"`
}
type partsView struct {
	tags    []sourceTag
	targets []listingTarget
	extra   map[int][]string
}

func (view *partsView) link(detailIndex, summaryIndex int) {
	if view == nil {
		return
	}
	if summaryIndex == len(view.targets)+1 {
		view.targets = append(view.targets, listingTarget{})
	}
	tag := view.tags[detailIndex]
	target := &view.targets[summaryIndex-1]
	target.Positions = append(target.Positions, tag.pos)
	// Repeats always occupy individual review rows.
	target.Repeat, target.Group = tag.repeat, tag.group
}

// Counts describe matching records, not interchangeable parts. Sheet numbers
// distinguish variants, even when two sheets have the same name. The key is
// literal: changing case or converting units could change a part's identity.
func componentCounts(detail [][]string, labels countLabels, view *partsView) [][]string {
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
	for i, row := range detail[1:] {
		sheet, ref, value := row[0], row[2], row[3]
		prefix := ""
		if match := numberedReference.FindStringSubmatch(ref); match != nil {
			prefix = match[1]
		}
		if reasons := reviewReasons(row, prefix, labels, head[2]); len(reasons) > 0 {
			view.link(i, len(rows))
			if view != nil && len(reasons) > 1 {
				view.extra[len(rows)] = reasons[1:]
			}
			rows = append(rows, []string{sheet, prefix, value, "", ref, reasons[0]})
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
		view.link(i, g.index)
		g.refs = append(g.refs, ref)
		g.units += n
	}
	for _, g := range open {
		finish(g)
	}
	return rows
}
