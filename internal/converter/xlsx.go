package converter

import (
	"archive/zip"
	"bytes"
	"errors"
	"fmt"
	"io"
	"strconv"
	"strings"
)

const (
	partsXLSXRows  = 20000
	partsXLSXUnits = 32767
	partsXLSXBytes = 16 << 20
)

var (
	errPartsXLSXLimit = errors.New("component workbook exceeds 20,000 rows or 16 MiB of XML")
	errPartsXLSXCell  = errors.New("component field exceeds 32,767 UTF-16 code units")
)

type workbookLabels struct {
	sheet, review, duplicate, missing string
}

func partsXLSX(sheets []Sheet, indices []int, lang string) ([]byte, int, error) {
	labels := workbookLabels{"Components", "Review", "Duplicate reference", "Missing reference"}
	switch lang {
	case "ru":
		labels = workbookLabels{"Компоненты", "Проверка", "Повтор обозначения", "Нет обозначения"}
	case "de":
		labels = workbookLabels{"Bauteile", "Prüfung", "Kennzeichen doppelt", "Kennzeichen fehlt"}
	}
	header := partsHeader(lang)
	rows := [][]string{append(header, labels.review)}

	// Remember the first occurrence so both sides of a duplicate are marked.
	type reference struct{ sheet, id string }
	first := make(map[reference]int)
	remaining := partsXLSXBytes
	err := walkComponents(sheets, indices, header, func(row []string, hiddenRef bool) error {
		if len(rows) > partsXLSXRows {
			return errPartsXLSXLimit
		}
		for _, s := range row {
			units := 0
			for _, r := range s {
				units++
				if r > 0xffff {
					units++
				}
				if units > partsXLSXUnits {
					return errPartsXLSXCell
				}
			}
			// Bound the duplicate index before allocating normalized keys.
			// The full encoded size (including markup) is checked on write.
			remaining -= len(s)
			if remaining < 0 {
				return errPartsXLSXLimit
			}
		}
		review := ""
		if !hiddenRef {
			key := reference{row[0], strings.ToUpper(strings.TrimSpace(row[2]))}
			if key.id == "" {
				review = labels.missing
			} else if n := first[key]; n != 0 {
				rows[n][6] = labels.duplicate
				review = labels.duplicate
			} else {
				first[key] = len(rows)
			}
		}
		rows = append(rows, append(row, review))
		return nil
	})
	if err != nil || len(rows) == 1 {
		return nil, 0, err
	}
	data, err := writeWorkbook(rows, labels.sheet)
	if err != nil {
		return nil, 0, err
	}
	return data, len(rows) - 1, nil
}

// Stream a single worksheet into the archive. Count uncompressed bytes,
// including the fixed metadata, independently of the compression ratio.
func writeWorkbook(rows [][]string, name string) ([]byte, error) {
	var out bytes.Buffer
	zw := zip.NewWriter(&out)
	remaining := partsXLSXBytes
	var entry io.Writer
	write := func(s string) error {
		if len(s) > remaining {
			return errPartsXLSXLimit
		}
		remaining -= len(s)
		_, err := io.WriteString(entry, s)
		return err
	}
	for _, file := range []struct{ path, data string }{
		{"[Content_Types].xml", workbookTypes},
		{"_rels/.rels", workbookRoot},
		{"xl/workbook.xml", fmt.Sprintf(workbookBook, name, name)},
		{"xl/_rels/workbook.xml.rels", workbookLinks},
		{"xl/styles.xml", workbookStyles},
		{"xl/worksheets/sheet1.xml", fmt.Sprintf(workbookSheet, len(rows))},
	} {
		var err error
		entry, err = zw.Create(file.path)
		if err != nil {
			return nil, err
		}
		if err := write(file.data); err != nil {
			return nil, err
		}
	}
	for i, row := range rows {
		if err := write(workbookRow(i+1, row)); err != nil {
			return nil, err
		}
	}
	if err := write(fmt.Sprintf(workbookEnd, len(rows))); err != nil {
		return nil, err
	}
	if err := zw.Close(); err != nil {
		return nil, err
	}
	return out.Bytes(), nil
}

func workbookRow(number int, row []string) string {
	var b strings.Builder
	b.Grow(640)
	if number == 1 {
		b.WriteString(`<row r="1" ht="25" customHeight="1">`)
	} else {
		fmt.Fprintf(&b, `<row r="%d">`, number)
	}
	for i, s := range row {
		style := 1 + number%2
		if number == 1 {
			style = 3
		} else if i == 6 && s != "" {
			style = 4
		}
		fmt.Fprintf(&b, `<c r="%c%d" s="%d"`, 'A'+i, number, style)
		if i == 0 && number > 1 {
			// Only the generated sheet number can be interpreted as a number.
			b.WriteString(`><v>` + s + `</v></c>`)
		} else if s == "" {
			b.WriteString("/>")
		} else {
			b.WriteString(` t="inlineStr"><is><t xml:space="preserve">`)
			workbookText(&b, s)
			b.WriteString(`</t></is></c>`)
		}
	}
	b.WriteString("</row>")
	return b.String()
}

// Escape XML and the SpreadsheetML _xHHHH_ convention. A literal token
// must escape its leading underscore, even when it spells "_x005F_".
func workbookText(b *strings.Builder, s string) {
	for i, r := range s {
		switch r {
		case '&':
			b.WriteString("&amp;")
		case '<':
			b.WriteString("&lt;")
		case '>':
			b.WriteString("&gt;")
		case '\r':
			b.WriteString("&#13;")
		case '_':
			if len(s)-i >= 7 && s[i+1] == 'x' && s[i+6] == '_' {
				if _, err := strconv.ParseUint(s[i+2:i+6], 16, 16); err == nil {
					b.WriteString("_x005F_")
					continue
				}
			}
			b.WriteByte('_')
		default:
			if (r < 32 && r != '\n' && r != '\t') || r == 0xfffe || r == 0xffff {
				fmt.Fprintf(b, "_x%04X_", r)
			} else {
				b.WriteRune(r)
			}
		}
	}
}

const workbookTypes = `<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>`

const workbookRoot = `<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>`

const workbookBook = `<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<bookViews><workbookView/></bookViews>
<sheets><sheet name="%s" sheetId="1" r:id="rId1"/></sheets>
<definedNames><definedName name="_xlnm.Print_Titles" localSheetId="0">'%s'!$1:$1</definedName></definedNames>
</workbook>`

const workbookLinks = `<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>`

const workbookSheet = `<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>
<dimension ref="A1:G%d"/>
<sheetViews><sheetView showGridLines="0" workbookViewId="0">
<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>
<selection pane="bottomLeft" activeCell="A2" sqref="A2"/>
</sheetView></sheetViews>
<sheetFormatPr defaultRowHeight="19"/>
<cols>
<col min="1" max="1" width="14" customWidth="1"/>
<col min="2" max="2" width="25" customWidth="1"/>
<col min="3" max="3" width="20" customWidth="1"/>
<col min="4" max="5" width="25" customWidth="1"/>
<col min="6" max="7" width="29" customWidth="1"/>
</cols><sheetData>`

const workbookEnd = `</sheetData><autoFilter ref="A1:G%d"/>
<pageMargins left="0.25" right="0.25" top="0.5" bottom="0.5" header="0.2" footer="0.2"/>
<pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/>
</worksheet>`

const workbookStyles = `<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="3">
<font><sz val="11"/><color rgb="FF193244"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><color rgb="FF803500"/><name val="Calibri"/></font>
</fonts>
<fills count="5">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFEDF5F7"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF164A5B"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFFE9BF"/></patternFill></fill>
</fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="5">
<xf xfId="0" numFmtId="0" fontId="0" fillId="0" borderId="0"/>
<xf xfId="0" numFmtId="0" fontId="0" fillId="0" borderId="0" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
<xf xfId="0" numFmtId="0" fontId="0" fillId="2" borderId="0" applyFill="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
<xf xfId="0" numFmtId="0" fontId="1" fillId="3" borderId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center"/></xf>
<xf xfId="0" numFmtId="0" fontId="2" fillId="4" borderId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>`
