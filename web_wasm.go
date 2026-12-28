//go:build js && wasm

// Entry point for a dedicated browser worker. Build with reader.go, bitmap.go,
// dxf.go, markers.go and locale.go instead of the desktop startup and file I/O.
package main

import (
	"archive/zip"
	"bytes"
	"errors"
	"fmt"
	"io"
	"sort"
	"strings"
	"syscall/js"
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

// Use the native record reader with smaller limits *before* allocating sheet
// arrays and inflating bitmaps. The initial budget also caps the record count
// since every item reserves at least 320 bytes.
func webRead(l language, data []byte) ([]Sheet, error) {
	r := splReader{lang: l, data: data, budget: webDecoded}
	if string(r.take(8)) != "\x07SPLAN80" {
		return nil, errors.New(l.tr(msgSignature))
	}
	r.take(9)
	r.text()
	r.text()
	r.take(4)
	count := r.count(l.tr(msgSheets), 1, webSheets)
	if count == 0 {
		r.fail(r.pos-4, "%s", l.tr(msgNoSheets))
	}
	// The reader's shared diagnostic quotes the desktop memory budget.
	diagnostic := func(err error) error {
		limit := l.tr(msgDecodedSize)
		return errors.New(strings.Replace(err.Error(), fmt.Sprintf(limit, splMaxDecoded>>20),
			fmt.Sprintf(limit, webDecoded>>20), 1))
	}
	if r.err != nil {
		return nil, diagnostic(r.err)
	}
	sheets := make([]Sheet, count)
	for i := range sheets {
		s, n := r.sheetFields(r.text())
		s.Items = r.items(n, 0)
		s.Footer = r.footer(i == count-1)
		if r.err != nil {
			return nil, fmt.Errorf(l.tr(msgReadError), i+1, diagnostic(r.err))
		}
		sheets[i] = s
	}
	return sheets, nil
}

// The writer assembles one sheet's DXF sections before calling Write. Guard
// high-expansion cases (many vertices, nested groups or long text columns)
// ahead of that step. The output writer separately enforces the exact byte cap.
func webInspect(items []*Item, depth int, remaining *int, images *bool) bool {
	for _, item := range items {
		if item.Kind == 9 {
			*images = true
		}
		*remaining -= 450 + depth*40 + len(item.Points)*100
		for _, line := range item.Lines {
			*remaining -= (1 + len(line)/200) * (500 + depth*20)
		}
		if *remaining < 0 || (len(item.Kids) != 0 && !webInspect(item.Kids, depth+1, remaining, images)) {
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

func webConvert(l language, data []byte) (map[string]any, error) {
	sheets, err := webRead(l, data)
	if err != nil {
		return nil, err
	}
	hasImages := false
	for _, sheet := range sheets {
		remaining := webOutput
		if !webInspect(sheet.Items, 0, &remaining, &hasImages) {
			return nil, webLimit(l)
		}
	}

	var out bytes.Buffer
	w := webWriter{dst: &out, left: webOutput, lang: l}
	ext := "dxf"
	var archive *zip.Writer
	if len(sheets) > 1 || hasImages {
		ext = "zip"
		archive = zip.NewWriter(&out)
	}
	images := make(map[string][]byte)
	notes := make(map[string]int)
	objects, texts := 0, 0
	for i, sheet := range sheets {
		if archive != nil {
			w.dst, err = archive.Create(fmt.Sprintf("Sheet_%03d.dxf", i+1))
			if err != nil {
				return nil, err
			}
		}
		d := drawing{lang: l, sheet: sheet, next: 255, bitmaps: images, warnings: notes}
		if err := d.emit(&w); err != nil {
			return nil, fmt.Errorf(l.tr(msgSheetError), i+1, err)
		}
		objects += d.count
		texts += d.ntext
	}
	if archive != nil {
		for name, bmp := range images {
			w.dst, err = archive.Create(name)
			if err != nil {
				return nil, err
			}
			if _, err := w.Write(bmp); err != nil {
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
	return map[string]any{"data": result, "ext": ext, "sheets": len(sheets),
		"texts": texts, "objects": objects, "warnings": list}, nil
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
	res, err := webConvert(l, data)
	if err != nil {
		return map[string]any{"error": err.Error()}
	}
	return res
}

func main() {
	js.Global().Set("splanConvert", js.FuncOf(webCall))
	select {}
}
