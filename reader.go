// Последовательное чтение несжатого SPLAN80. Координаты остаются в единицах
// источника (0,1 мм, ось Y направлена вниз). Срезы Raw, Tail и Attr ссылаются
// на исходный буфер, поэтому после разбора его нельзя изменять.
package main

import (
	"bytes"
	"compress/zlib"
	"encoding/binary"
	"fmt"
	"io"
	"math"
	"regexp"
	"strings"
	"unicode/utf16"
)

type Point struct{ X, Y float64 }

type Sheet struct {
	Name   string
	W, H   int
	Items  []*Item
	Footer int
}

type Item struct {
	Pos, Kind               int
	Raw, Tail, Attr, Bitmap []byte
	Points                  []Point
	Kids                    []*Item
	Lines                   []string
	Font, Title             string
	Align                   int
	Hidden                  bool
}

const (
	splMaxInput   = 256 << 20
	splMaxDecoded = 384 << 20
	splMaxBitmap  = 64 << 20
	splMaxObjects = 1_000_000
	splMaxUnits   = 8_000_000
	splMaxDepth   = 64
	splMaxSheets  = 10_000
)

var splVariable = regexp.MustCompile(`<[^<>]+>`)

// i32 читает знаковое поле из уже проверенного участка данных.
func i32(b []byte, offset int) int {
	return int(int32(binary.LittleEndian.Uint32(b[offset:])))
}

type splReader struct {
	lang                 language
	data                 []byte
	pos, objects, budget int
	err                  error
}

// Сохраняем только первую ошибку. Нераспознанные записи не пропускаем.
func (r *splReader) fail(pos int, format string, args ...any) {
	if r.err == nil {
		r.err = fmt.Errorf("0x%X: %s", pos, fmt.Sprintf(format, args...))
	}
}

func (r *splReader) take(n int) []byte {
	if r.err != nil {
		return nil
	}
	if n < 0 || n > len(r.data)-r.pos {
		r.fail(r.pos, r.lang.tr(msgEOF), n, len(r.data)-r.pos)
		return nil
	}
	start := r.pos
	r.pos += n
	return r.data[start:r.pos:r.pos]
}

// Учитываем суммарную стоимость всех распакованных картинок, новых строк,
// массивов и записей. Срезы входных данных не требуют повторного выделения.
func (r *splReader) reserve(n int) bool {
	if r.err != nil {
		return false
	}
	if n < 0 || n > r.budget {
		r.fail(r.pos, r.lang.tr(msgDecodedSize), splMaxDecoded>>20)
		return false
	}
	r.budget -= n
	return true
}

func (r *splReader) number() int {
	b := r.take(4)
	if b == nil {
		return 0
	}
	return i32(b, 0)
}

// У большинства массивов записан индекс последнего элемента, а не длина.
func (r *splReader) count(what string, add, maximum int) int {
	pos := r.pos
	n := int64(r.number()) + int64(add)
	if r.err != nil {
		return 0
	}
	if n < 0 || n > int64(maximum) {
		r.fail(pos, r.lang.tr(msgCount), what, n, maximum)
		return 0
	}
	return int(n)
}

// Длина строки задана в 16-битных единицах. Проверяем суррогатные пары,
// чтобы повреждённые имена и маркировки не заменялись молча на U+FFFD.
func (r *splReader) text() string {
	n := r.count(r.lang.tr(msgUnits), 0, splMaxUnits)
	if n == 0 {
		return ""
	}
	start := r.pos
	b := r.take(n * 2)
	if !r.reserve(n * 3) {
		return ""
	}
	var out strings.Builder
	out.Grow(3 * n)
	for i := 0; i < len(b); i += 2 {
		c := rune(binary.LittleEndian.Uint16(b[i:]))
		if utf16.IsSurrogate(c) {
			if c > 0xdbff || i+4 > len(b) {
				r.fail(start+i, r.lang.tr(msgSurrogate))
				return ""
			}
			low := rune(binary.LittleEndian.Uint16(b[i+2:]))
			if low < 0xdc00 || low > 0xdfff {
				r.fail(start+i+2, r.lang.tr(msgSurrogatePair))
				return ""
			}
			c = utf16.DecodeRune(c, low)
			i += 2
		}
		out.WriteRune(c)
	}
	return out.String()
}

func (r *splReader) font() string {
	n := r.count(r.lang.tr(msgFontBytes), 0, 255)
	b := r.take(n + 1)
	if b == nil {
		return ""
	}
	if int(b[0]) != n {
		r.fail(r.pos-n-1, r.lang.tr(msgFontLength))
		return ""
	}
	if !r.reserve(2 * n) {
		return ""
	}
	var out strings.Builder
	out.Grow(2 * n)
	for _, ch := range b[1:] {
		out.WriteRune(rune(ch))
	}
	return out.String()
}

func (r *splReader) scalar(b []byte, offset int) float64 {
	v := float64(math.Float32frombits(binary.LittleEndian.Uint32(b[offset:])))
	if math.IsNaN(v) || math.Abs(v) > 1e8 {
		r.fail(r.pos-len(b)+offset, r.lang.tr(msgCoordinate))
		return 0
	}
	return v
}

func (r *splReader) points(n int) []Point {
	data := r.take(n * 8)
	if !r.reserve(16 * n) {
		return nil
	}
	pts := make([]Point, n)
	for i := range pts {
		pts[i] = Point{r.scalar(data, i*8), r.scalar(data, i*8+4)}
		if r.err != nil {
			return nil
		}
	}
	return pts
}

// У zlib-потока нет отдельного поля длины. bytes.Reader реализует
// io.ByteReader: декодер останавливается точно перед хвостом записи.
func (r *splReader) bitmap() []byte {
	if r.err != nil {
		return nil
	}
	start := r.pos
	b := r.data[start:]
	if len(b) > splMaxBitmap {
		b = b[:splMaxBitmap]
	}
	src := bytes.NewReader(b)
	z, err := zlib.NewReader(src)
	if err != nil {
		r.fail(start, r.lang.tr(msgZlib), err)
		return nil
	}
	defer z.Close()
	var prefix [4]byte
	if _, err = io.ReadFull(z, prefix[:]); err != nil {
		r.fail(start, r.lang.tr(msgBMPSize), err)
		return nil
	}
	n := i32(prefix[:], 0)
	if n < 54 || n > splMaxBitmap-4 {
		r.fail(start, r.lang.tr(msgBMPLength), n)
		return nil
	}
	if !r.reserve(n) {
		return nil
	}
	bmp := make([]byte, n)
	if _, err = io.ReadFull(z, bmp); err != nil {
		r.fail(start, r.lang.tr(msgBMPDecode), err)
		return nil
	}
	// Чтение до EOF проверяет контрольную сумму и заявленный размер.
	var last [1]byte
	if k, err := z.Read(last[:]); k != 0 || err != io.EOF {
		r.fail(start, r.lang.tr(msgBMPStream))
		return nil
	}
	if string(bmp[:2]) != "BM" {
		r.fail(start, r.lang.tr(msgBMPFormat))
		return nil
	}
	w, h := i32(bmp, 18), i32(bmp, 22)
	if w < 1 || w > 100000 || h == 0 || h < -100000 || h > 100000 {
		r.fail(start, r.lang.tr(msgBMPBounds), w, h)
		return nil
	}
	r.pos += len(b) - src.Len()
	return bmp
}

func (r *splReader) items(n, depth int) []*Item {
	if r.err != nil {
		return nil
	}
	// Минимальная запись — пустая группа из пяти байт.
	if n > splMaxObjects-r.objects || n > (len(r.data)-r.pos)/5 {
		r.fail(r.pos, r.lang.tr(msgObjects), n)
		return nil
	}
	if !r.reserve(n * 8) {
		return nil
	}
	items := make([]*Item, n)
	for i := range items {
		items[i] = r.item(depth, 0)
		if r.err != nil {
			return nil
		}
	}
	return items
}

func (r *splReader) component(o *Item, depth int) {
	tag, val := r.item(depth+1, -1), r.item(depth+1, -2)
	flags := r.take(4)
	if r.err != nil {
		return
	}
	tag.Hidden, val.Hidden = flags[3] == 0, flags[2] == 0
	if !r.reserve((len(o.Kids) + 2) * 16) {
		return
	}
	o.Kids = append(o.Kids, tag, val)
	name, template := r.text(), r.text()
	o.Title = tag.Lines[0]
	if o.Title == "" {
		o.Title = strings.SplitN(name, "\r", 2)[0]
	}
	if o.Title == "" {
		o.Title = template
	}
	r.take(17) // Номер, положение подписи и флаги.
	// Дополнительные графы спецификации.
	for i := 0; i < 4; i++ {
		r.text()
	}
	r.take(10)
}

func (r *splReader) item(depth, implicit int) *Item {
	if r.err != nil {
		return nil
	}
	if depth > splMaxDepth || r.objects >= splMaxObjects {
		r.fail(r.pos, r.lang.tr(msgDepth))
		return nil
	}
	if !r.reserve(320) {
		return nil
	}
	r.objects++
	o := &Item{Pos: r.pos, Kind: implicit}
	if implicit == 0 {
		b := r.take(1)
		if b == nil {
			return nil
		}
		o.Kind = int(b[0])
		if o.Kind < 1 || o.Kind > 12 {
			r.fail(o.Pos, r.lang.tr(msgUnsupported), o.Kind)
			return nil
		}
	}
	if o.Kind == 6 || o.Kind == 7 {
		n := r.count(r.lang.tr(msgGroupItems), 1, splMaxObjects)
		o.Kids = r.items(n, depth+1)
		if o.Kind == 7 && r.err == nil {
			r.component(o, depth)
		}
		return o
	}
	b := r.take(23)
	if r.err != nil {
		return nil
	}
	if implicit != 0 {
		// У двух подписей компонента байт типа отсутствует.
		o.Raw = make([]byte, 24)
		copy(o.Raw[1:], b)
	} else {
		o.Raw = r.data[o.Pos:r.pos:r.pos]
	}
	switch o.Kind {
	case 1, 2, 4, 5, 8, 12:
		var n int
		switch o.Kind {
		case 2:
			n = 5
		case 8:
			n = 1
		default:
			n = r.count(r.lang.tr(msgVertices), 1, splMaxObjects)
			if n < 2 {
				r.fail(o.Pos, r.lang.tr(msgTooFewVertices))
				return nil
			}
		}
		o.Points = r.points(n)
		lengths := [13]int{1: 47, 2: 31, 4: 21, 5: 27, 12: 21}
		o.Tail = r.take(lengths[o.Kind])
		if o.Kind == 1 && r.err == nil {
			for off := 0; off < 16; off += 4 {
				r.scalar(o.Tail, off)
			}
		}
	case 9:
		o.Points = r.points(4)
		o.Bitmap = r.bitmap()
		o.Tail = r.take(4)
	case 10:
		o.Points = r.points(4)
		align := r.take(1)
		if r.err != nil {
			return nil
		}
		o.Align = int(align[0])
		o.Font = r.font()
		o.Attr = r.take(9)
		n := r.count(r.lang.tr(msgTextLines), 0, splMaxObjects)
		if n > (len(r.data)-r.pos)/4 {
			r.fail(r.pos, r.lang.tr(msgLinesShort), n)
			return nil
		}
		if !r.reserve(n * 16) {
			return nil
		}
		o.Lines = make([]string, n)
		for i := range o.Lines {
			o.Lines[i] = r.text()
			if r.err != nil {
				return nil
			}
		}
		o.Tail = r.take(7)
	case 3, 11, -1, -2:
		o.Points = r.points(4)
		txt := r.text()
		o.Font = r.font()
		o.Attr = r.take(14)
		r.text() // Не выполняем и не переносим гиперссылку.
		r.take(16)
		o.Tail = r.take(22)
		if o.Kind == 11 {
			contact := r.text()
			if txt == "" {
				txt = contact
			}
		} else if o.Kind == -1 {
			txt = r.text()
		} else if splVariable.MatchString(txt) {
			txt = r.resolvedOrLiteral(txt)
		}
		o.Lines = []string{txt}
	}
	return o
}

// A label containing <...> may be literal (e.g. "x < y > z") or may
// have a second, resolved string. Do not consume the following record
// unless a complete, plausible counted string is present. A component's
// reference designator is different: its expansion is mandatory.
func (r *splReader) resolvedOrLiteral(literal string) string {
	if r.err != nil || len(r.data)-r.pos < 4 {
		return literal
	}
	n := i32(r.data, r.pos)
	if n < 0 || n > splMaxUnits || n > (len(r.data)-r.pos-4)/2 {
		return literal
	}
	b := r.data[r.pos+4 : r.pos+4+2*n]
	for i := 0; i < len(b); i += 2 {
		c := binary.LittleEndian.Uint16(b[i:])
		if c < 32 && c != '\t' {
			return literal
		}
	}
	return r.text()
}

// Поля после имени листа. Одна и та же проверка используется и при выборе
// длины предыдущего окончания, без чтения предположительного имени.
func (r *splReader) sheetFields(name string) (Sheet, int) {
	s := Sheet{Name: name}
	at := r.pos
	s.H = r.number()
	s.W = r.number()
	grid := r.number()
	if s.H < 1 || s.H > 100000 || s.W < 1 || s.W > 100000 || grid < 0 || grid > 100000 {
		r.fail(at, r.lang.tr(msgSheetSize), s.W, s.H, grid)
		return Sheet{}, 0
	}
	r.take(12)
	return s, r.count(r.lang.tr(msgSheetObjects), 1, splMaxObjects)
}

func (r *splReader) footer(last bool) int {
	if r.err != nil {
		return 0
	}
	at := r.pos
	if string(r.take(8)) != "\xff\xff\xff\xff\xff\xff\xff\xff" {
		r.fail(at, r.lang.tr(msgFooter))
		return 0
	}
	fallback := 0
	for _, size := range []int{102, 104} {
		next := at + size
		if last {
			if next == len(r.data) {
				r.pos = next
				return size
			}
			continue
		}
		if len(r.data)-next < 32+102 {
			continue
		}
		// Сначала проверяем границы без выделения памяти под ложное имя.
		units := i32(r.data, next)
		if units < 0 || units > splMaxUnits || 2*units > len(r.data)-next-32-102 {
			continue
		}
		probe := *r
		probe.pos = next + 4 + 2*units
		_, n := probe.sheetFields("")
		if probe.err == nil && n <= (len(r.data)-probe.pos-102)/5 {
			// A short, empty sheet name can make a header two bytes
			// before the real one look valid. Prefer a candidate that
			// also starts with an object or an empty-sheet footer.
			if fallback == 0 {
				fallback = size
			}
			first := r.data[probe.pos:]
			if (n == 0 && string(first[:8]) == "\xff\xff\xff\xff\xff\xff\xff\xff") ||
				(n > 0 && first[0] >= 1 && first[0] <= 12) {
				r.pos = next
				return size
			}
		}
	}
	// Preserve the exact diagnostic for e.g. a new, unknown object type.
	if fallback != 0 {
		r.pos = at + fallback
		return fallback
	}
	if last {
		r.fail(at, r.lang.tr(msgFooterLength), len(r.data)-at)
	} else {
		r.fail(at, r.lang.tr(msgNextSheet))
	}
	return 0
}

func parseSPL(data []byte) ([]Sheet, error) {
	return systemLanguage().parseSPL(data)
}
func (l language) parseSPL(data []byte) ([]Sheet, error) {
	if len(data) > splMaxInput {
		return nil, fmt.Errorf(l.tr(msgFileSize), splMaxInput>>20)
	}
	r := splReader{lang: l, data: data, budget: splMaxDecoded}
	if string(r.take(8)) != "\x07SPLAN80" {
		return nil, fmt.Errorf("%s", l.tr(msgSignature))
	}
	r.take(9)
	r.text()
	r.text()
	r.take(4)
	pages := r.count(l.tr(msgSheets), 1, splMaxSheets)
	if pages == 0 {
		r.fail(r.pos-4, l.tr(msgNoSheets))
	}
	if r.err != nil {
		return nil, r.err
	}
	sheets := make([]Sheet, pages)
	for i := range sheets {
		name := r.text()
		s, n := r.sheetFields(name)
		s.Items = r.items(n, 0)
		s.Footer = r.footer(i == pages-1)
		if r.err != nil {
			return nil, fmt.Errorf(l.tr(msgReadError), i+1, r.err)
		}
		sheets[i] = s
	}
	return sheets, nil
}
