//go:build js && wasm

package converter

import (
	"archive/zip"
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"sort"
	"strings"
	"syscall/js"
	"unicode"
)

const (
	webInput   = 16 << 20
	webSheets  = 100
	webDecoded = 32 << 20
	webOutput  = 32 << 20
)

func systemLanguage() language { return english }

func webLimit(l language) error {
	if l == russian {
		return errors.New("Схема слишком сложна для браузера. Используйте настольную версию.")
	}
	return errors.New("This drawing is too complex for the browser. Use the desktop version.")
}

// The writer assembles one sheet's DXF sections before calling Write. Guard
// high-expansion cases (many vertices, nested groups or long text columns)
// ahead of that step. The output writer separately enforces the exact byte cap.
func webInspect(items []*Item, depth int, remaining *int, images *bool, omitFrame bool) bool {
	for _, item := range items {
		if item.Kind == 9 && (!omitFrame || !item.onFrame()) {
			*images = true
		}
		*remaining -= 450 + depth*40 + len(item.Points)*100
		for _, line := range item.Lines {
			*remaining -= (1 + len(line)/200) * (500 + depth*20)
		}
		if *remaining < 0 || (len(item.Kids) != 0 && !webInspect(item.Kids, depth+1, remaining, images, omitFrame)) {
			return false
		}
	}
	return true
}

// Budget the uncompressed DXF and BMP payload across all entries.
type webWriter struct {
	dst  io.Writer
	left int
	lang language
}

func (w *webWriter) Write(b []byte) (int, error) {
	if len(b) > w.left {
		return 0, webLimit(w.lang)
	}
	w.left -= len(b)
	return w.dst.Write(b)
}

func (w *webWriter) WriteString(s string) (int, error) {
	if len(s) > w.left {
		return 0, webLimit(w.lang)
	}
	w.left -= len(s)
	return io.WriteString(w.dst, s)
}

// Keep tab labels short. Never use a sheet name as a download path.
func webSheetName(name string) string {
	var label strings.Builder
	count := 0
	for _, c := range name {
		if unicode.IsControl(c) || unicode.In(c, unicode.Cf, unicode.Zl, unicode.Zp) {
			continue
		}
		if count == 80 {
			label.WriteRune('…')
			break
		}
		label.WriteRune(c)
		count++
	}
	return strings.TrimSpace(label.String())
}

func webSheetInfo(sheet Sheet) map[string]any {
	return map[string]any{"name": webSheetName(sheet.Name), "width": sheet.W, "height": sheet.H}
}

// A requested subset always uses the original sheet numbers. Do not
// silently fall back to the full drawing on a bad selection.
func webIndices(request js.Value, count int) ([]int, error) {
	if request.IsUndefined() {
		all := make([]int, count)
		for i := range all {
			all[i] = i
		}
		return all, nil
	}
	bad := errors.New("Invalid sheet selection.")
	if !js.Global().Get("Array").Call("isArray", request).Bool() || request.Length() < 1 || request.Length() > count {
		return nil, bad
	}
	seen := make([]bool, count)
	selected := make([]int, request.Length())
	for i := range selected {
		v := request.Index(i)
		if v.Type() != js.TypeNumber || !js.Global().Get("Number").Call("isInteger", v).Bool() ||
			v.Float() < 0 || v.Float() >= float64(count) || seen[v.Int()] {
			return nil, bad
		}
		selected[i] = v.Int()
		seen[v.Int()] = true
	}
	return selected, nil
}

func webConvert(l language, data []byte, libreCAD bool, encoding string, request js.Value, partsLang, format string) (map[string]any, error) {
	sheets, err := l.parseWithEncoding(data, webInput, webSheets, webDecoded, encoding)
	if err != nil {
		return nil, err
	}
	indices, err := webIndices(request, len(sheets))
	if err != nil {
		return nil, err
	}
	// An unframed copy is a separate download for explicitly chosen sheets.
	// Never apply the filter to the full preview or a component list.
	omitFrame := format == "unframed"
	if omitFrame && request.IsUndefined() {
		return nil, errors.New("Invalid sheet selection.")
	}
	if partsLang != "" && !omitFrame {
		reply := make(map[string]any)
		var table []byte
		var rows int
		var preview bytes.Buffer
		var targets []byte
		switch format {
		case "listing":
			// The Excel page opens the full list before a drawing exists.
			// Keep sheet selection available even for an empty or oversized list.
			if request.IsUndefined() {
				info := make([]any, len(sheets))
				for i, sheet := range sheets {
					info[i] = webSheetInfo(sheet)
				}
				reply["sheetInfo"] = info
				reply["sheets"] = len(sheets)
				reply["encoding"] = sheets[0].LegacyEncoding
			}
			// The preview and download must refer to exactly the same rows.
			var detail, counts [][]string
			var view partsView
			detail, counts, err = componentTables(sheets, indices, partsLang, &view)
			if err == nil && len(detail) > 1 {
				rows = len(detail) - 1
				table, err = encodePartsWorkbook(detail, counts, partsLang)
				if err == nil {
					// Append secondary reasons to the preview only, after writing XLSX.
					for i, reasons := range view.extra {
						counts[i] = append(counts[i], reasons...)
					}
					encoder := json.NewEncoder(&preview)
					encoder.SetEscapeHTML(false)
					err = encoder.Encode(counts[1:])
					if err == nil {
						targets, err = json.Marshal(view.targets)
					}
				}
			}
			format = "xlsx"
		case "xlsx":
			table, rows, err = partsXLSX(sheets, indices, partsLang)
		case "csv":
			table, rows, err = partsCSV(sheets, indices, partsLang)
		default:
			return nil, errors.New("unknown component format")
		}
		switch {
		case errors.Is(err, errPartsXLSXCell):
			reply["cellLimit"] = true
			return reply, nil
		case errors.Is(err, errPartsXLSXLimit), errors.Is(err, errPartsCSVLimit):
			reply["partsLimit"] = true
			return reply, nil
		case err != nil:
			return map[string]any{"failed": true}, nil
		}
		result := js.Global().Get("Uint8Array").New(len(table))
		js.CopyBytesToJS(result, table)
		reply["data"], reply["ext"] = result, format
		reply["rows"], reply["sheets"] = rows, len(indices)
		if preview.Len() != 0 {
			reply["counts"] = preview.String()
			reply["targets"] = string(targets)
		}
		return reply, nil
	}
	hasImages := false
	for _, i := range indices {
		sheet := sheets[i]
		remaining := webOutput
		if !webInspect(sheet.Items, 0, &remaining, &hasImages, omitFrame) {
			return nil, webLimit(l)
		}
	}

	var out bytes.Buffer
	w := webWriter{dst: &out, left: webOutput, lang: l}
	ext := "dxf"
	var archive *zip.Writer
	if len(indices) > 1 || hasImages {
		ext = "zip"
		archive = zip.NewWriter(&out)
	}
	images := make(map[string][]byte)
	notes := make(map[string]int)
	objects, texts := 0, 0
	previews := make([]any, 0, len(indices))
	left := totalPreviewBytes
	var imageBudget previewImageBudget
	for _, i := range indices {
		sheet := sheets[i]
		if archive != nil {
			w.dst, err = archive.Create(fmt.Sprintf("Sheet_%03d.dxf", i+1))
			if err != nil {
				return nil, err
			}
		}
		d := drawing{lang: l, libreCAD: libreCAD, omitFrame: omitFrame, sheet: sheet, next: 255, bitmaps: images, warnings: notes}
		if request.IsUndefined() && left > 0 {
			d.previewLabels = &previewLabels{}
		}
		if err := d.emit(&w); err != nil {
			return nil, fmt.Errorf(l.tr(msgSheetError), i+1, err)
		}
		if request.IsUndefined() {
			svg, skipped := d.previewWithImages(left, &imageBudget)
			left -= len(svg)
			page := webSheetInfo(sheet)
			page["images"], page["skipped"], page["svg"] = d.nimages, skipped, svg
			page["frame"], page["unframed"] = d.nframe, d.nvisible-d.nframe
			if svg != "" && d.previewLabels != nil && len(d.previewLabels.refs) != 0 {
				// Each sheet maps source field positions to SVG text nodes.
				refs, err := json.Marshal(d.previewLabels.refs)
				if err != nil {
					return nil, err
				}
				page["references"] = string(refs)
				if len(d.previewLabels.pairs) > 0 {
					pairs, err := json.Marshal(d.previewLabels.pairs)
					if err != nil {
						return nil, err
					}
					page["fieldPairs"] = string(pairs)
				}
			}
			previews = append(previews, page)
		}
		objects += d.count
		texts += d.ntext
	}
	if archive != nil {
		// Match desktop ZIP order even when multiple sheets share assets.
		names := make([]string, 0, len(images))
		for name := range images {
			names = append(names, name)
		}
		sort.Strings(names)
		for _, name := range names {
			w.dst, err = archive.Create(name)
			if err != nil {
				return nil, err
			}
			if _, err := w.Write(images[name]); err != nil {
				return nil, err
			}
		}
		if err := archive.Close(); err != nil {
			return nil, err
		}
	}
	if out.Len() > webOutput {
		return nil, webLimit(l)
	}
	warnings := make([]string, 0, len(notes))
	for msg, n := range notes {
		warnings = append(warnings, fmt.Sprintf("%s (%d)", msg, n))
	}
	sort.Strings(warnings)
	list := make([]any, len(warnings))
	for i, msg := range warnings {
		list[i] = msg
	}
	result := js.Global().Get("Uint8Array").New(out.Len())
	js.CopyBytesToJS(result, out.Bytes())
	reply := map[string]any{"previews": previews, "data": result, "ext": ext, "sheets": len(indices),
		"texts": texts, "objects": objects, "warnings": list, "encoding": sheets[0].LegacyEncoding}
	if omitFrame {
		reply["unframed"] = true
	}
	return reply, nil
}

func webCall(_ js.Value, args []js.Value) (result any) {
	l := english
	if len(args) > 1 {
		l, _ = selectedLanguage(args[1].String(), english)
	}
	defer func() {
		if recover() != nil {
			msg := "The drawing could not be converted in this browser."
			if l == russian {
				msg = "Не удалось преобразовать чертёж в этом браузере."
			}
			result = map[string]any{"error": msg}
		}
	}()
	if len(args) == 0 || !args[0].InstanceOf(js.Global().Get("Uint8Array")) {
		return map[string]any{"error": l.tr(msgSignature)}
	}
	n := args[0].Length()
	if n < 0 || n > webInput {
		return map[string]any{"error": fmt.Sprintf(l.tr(msgFileSize), webInput>>20)}
	}
	data := make([]byte, n)
	js.CopyBytesToGo(data, args[0])
	libreCAD := len(args) > 2 && args[2].Type() == js.TypeBoolean && args[2].Bool()
	encoding := "auto"
	if len(args) > 3 && args[3].Type() == js.TypeString {
		encoding = args[3].String()
	}
	request := js.Undefined()
	if len(args) > 4 {
		request = args[4]
	}
	partsLang, format := "", "csv"
	if len(args) > 5 && args[5].Type() == js.TypeString {
		partsLang = args[5].String()
	}
	if len(args) > 6 && args[6].Type() == js.TypeString {
		format = args[6].String()
	}
	res, err := webConvert(l, data, libreCAD, encoding, request, partsLang, format)
	if err != nil {
		return map[string]any{"error": err.Error()}
	}
	return res
}

// Main starts the conversion worker inside the browser.
func Main() {
	js.Global().Set("splanConvert", js.FuncOf(webCall))
	select {}
}
