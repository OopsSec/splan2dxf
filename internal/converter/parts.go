package converter

import (
	"bytes"
	"encoding/csv"
	"errors"
	"strconv"
	"strings"
	"unicode"
)

const partsCSVLimit = 8 << 20

var errPartsCSVLimit = errors.New("component CSV exceeds 8 MiB")

// Limit encoded bytes, including CSV quoting, the BOM and line endings.
type partsBuffer struct{ buf bytes.Buffer }

func (b *partsBuffer) Write(p []byte) (int, error) {
	if len(p) > partsCSVLimit-b.buf.Len() {
		return 0, errPartsCSVLimit
	}
	return b.buf.Write(p)
}

// Quoting a CSV cell alone does not stop spreadsheet formula evaluation.
func partsCell(s string) string {
	// csv.Writer with UseCRLF drops bare carriage returns inside a field.
	if strings.ContainsRune(s, '\r') {
		s = strings.ReplaceAll(strings.ReplaceAll(s, "\r\n", "\n"), "\r", "\n")
	}
	for _, r := range s {
		switch r {
		case '=', '+', '-', '@', '＝', '＋', '－', '＠', '\t', '\n':
			return "'" + s
		}
		if !unicode.IsSpace(r) && !unicode.IsControl(r) && !unicode.Is(unicode.Cf, r) {
			break
		}
	}
	return s
}

func partsHeader(lang string) []string {
	switch lang {
	case "ru":
		return []string{"№ листа", "Имя листа", "Обозначение", "Значение", "Название", "Скрытые поля"}
	case "de":
		return []string{"Blatt", "Blattname", "Kennzeichen", "Wert", "Name", "Ausgeblendete Felder"}
	}
	return []string{"Sheet", "Sheet name", "Reference", "Value", "Name", "Hidden fields"}
}

func partsCSV(sheets []Sheet, indices []int, lang string) ([]byte, int, error) {
	var out partsBuffer
	out.buf.WriteString("\xef\xbb\xbf")
	w := csv.NewWriter(&out)
	w.UseCRLF = true
	header := partsHeader(lang)
	if lang == "ru" || lang == "de" {
		w.Comma = ';'
	}
	if err := w.Write(header); err != nil {
		return nil, 0, err
	}
	count := 0
	err := walkComponents(sheets, indices, header, func(row []string, _ bool, _ int) error {
		for i, s := range row {
			if len(s) > partsCSVLimit {
				return errPartsCSVLimit
			}
			row[i] = partsCell(s)
		}
		count++
		return w.Write(row)
	})
	if err != nil || count == 0 {
		return nil, 0, err
	}
	w.Flush()
	if err := w.Error(); err != nil {
		return nil, 0, err
	}
	return out.buf.Bytes(), count, nil
}

// Visit stored components in the requested sheet order without inferring
// items from text. Hand both exporters raw fields with hidden data removed.
func walkComponents(sheets []Sheet, indices []int, header []string, visit func(row []string, hiddenRef bool, tagPos int) error) error {
	var walk func([]*Item, bool, string, string) error
	walk = func(items []*Item, hidden bool, number, name string) error {
		for _, o := range items {
			if o.Kind != 6 && o.Kind != 7 {
				continue
			}
			hide := hidden || o.Hidden
			if o.Kind == 7 {
				row, hiddenRef, err := componentRow(o, hide, number, name, header)
				if err != nil {
					return err
				}
				pos := 0
				if !hiddenRef && strings.TrimSpace(row[2]) != "" {
					pos = o.Kids[len(o.Kids)-2].Pos
				}
				if err := visit(row, hiddenRef, pos); err != nil {
					return err
				}
			}
			if err := walk(o.Kids, hide, number, name); err != nil {
				return err
			}
		}
		return nil
	}
	for _, index := range indices {
		if index < 0 || index >= len(sheets) {
			return errors.New("invalid component sheet index")
		}
		sheet := sheets[index]
		if err := walk(sheet.Items, false, strconv.Itoa(index+1), sheet.Name); err != nil {
			return err
		}
	}
	return nil
}

// Both readers append the reference and value after the drawing children.
// Title may repeat a hidden reference. Only use its fallback name when the
// reference is known to be visible and empty.
func componentRow(o *Item, hidden bool, number, name string, header []string) ([]string, bool, error) {
	n := len(o.Kids)
	if n < 2 || o.Kids[n-2].Kind != -1 || o.Kids[n-1].Kind != -2 {
		return nil, false, errors.New("missing component fields")
	}
	row := []string{number, name, "", "", "", ""}
	var omitted []string
	for i, field := range o.Kids[n-2:] {
		if hidden || field.Hidden {
			omitted = append(omitted, header[2+i])
		} else if len(field.Lines) > 0 {
			row[2+i] = field.Lines[0]
			if i == 0 && row[2] == "" {
				row[4] = o.Title
			}
		}
	}
	row[5] = strings.Join(omitted, ", ")
	return row, hidden || o.Kids[n-2].Hidden, nil
}
