package converter

// Render the vector entities just emitted by drawing.emit. This is a small,
// closed set of records, not a reader for third-party DXF or SVG files.
import (
	"bytes"
	"encoding/base64"
	"encoding/binary"
	"image"
	"image/png"
	"io"
	"math"
	"strconv"
	"strings"
	"unicode/utf8"
)

const (
	maxPreviewEntities = 12000
	maxPreviewBytes    = 4 << 20
	totalPreviewBytes  = 8 << 20
)

// Bound a single SVG label and its optional search hint. Longer source
// lines keep their original per-TEXT rendering and search behaviour.
const maxJoinedRunes = 2048

func singlePreviewLabel(s string) bool {
	return len(s) <= maxJoinedRunes*utf8.UTFMax && utf8.RuneCountInString(s) <= maxJoinedRunes
}

// One-based DXF entity ordinals, inclusive. Record boundaries at the writer,
// never by guessing from adjacent text, identical styles or shared endpoints.
type previewRun struct{ first, last int }

func (d *drawing) trackLabel(o *Item, line string, spans int) {
	if spans > 1 && singlePreviewLabel(line) {
		d.joinedLabels = append(d.joinedLabels, previewRun{d.count + 1, d.count + spans})
		spans = 1
	}
	if d.previewLabels != nil {
		d.previewLabels.add(o, spans)
	}
}

// Only the browser needs the ordinal of each visible reference in the SVG.
// A caption, pin or value may have exactly the same text as a reference.
// Unjoined spans occupy multiple text nodes and cannot be targeted as one.
type previewLabels struct {
	visible int
	refs    map[int]int
	pairs   []int
}

// Both readers put the reference and value last in a component. Record only
// the first SVG ordinal of a verified pair of single, visible text nodes.
// Never infer ownership from nearby text or a matching reference on the sheet.
func (p *previewLabels) component(o *Item) {
	n := len(o.Kids)
	if o.Hidden || n < 2 {
		return
	}
	ref, value := o.Kids[n-2], o.Kids[n-1]
	if ref.Kind != -1 || value.Kind != -2 || ref.Hidden || value.Hidden ||
		len(ref.Lines) != 1 || len(value.Lines) != 1 {
		return
	}
	if i, ok := p.refs[ref.Pos]; ok && i >= 0 && p.visible == i+2 && p.visible <= maxPreviewEntities {
		p.pairs = append(p.pairs, i)
	}
}

// The position of the reference field survives parsing the same file again
// for a different sheet selection. Labels and traversal order need not match.
func (p *previewLabels) add(o *Item, spans int) {
	if o.Kind == -1 && o.Pos > 0 && spans == 1 && p.visible < maxPreviewEntities {
		if p.refs == nil {
			p.refs = make(map[int]int)
		}
		if _, seen := p.refs[o.Pos]; seen {
			p.refs[o.Pos] = -1
		} else {
			p.refs[o.Pos] = p.visible
		}
	}
	p.visible += spans
}

// Decode each DXF group before joining. Percent runs are escaped
// independently and can otherwise form new escapes across a boundary.
var literalText = strings.NewReplacer("^ ", "^", "%%%%%%", "%%")

// Values are never spliced into markup. Geometry is parsed as numbers, the
// only free-form content goes into an escaped text node. No scripts, fonts,
// stylesheets, filenames or other external resources are referenced.
var previewText = strings.NewReplacer(
	"&", "&amp;", "<", "&lt;", ">", "&gt;",
)

func xmlText(s string) string {
	return previewText.Replace(strings.Map(func(c rune) rune {
		if (c < 32 && c != 9) || c == 0xfffe || c == 0xffff {
			return 0xfffd
		}
		return c
	}, s))
}

type vectorEntity struct {
	kind, text, style, line, layer string
	imageHandle                    string
	fields                         [100]float64
	x, y                           []float64
	color, weight                  int
}

func (e *vectorEntity) read(code int, value string) bool {
	switch code {
	case 1:
		e.text = literalText.Replace(value)
	case 6:
		e.line = value
	case 7:
		e.style = value
	case 8:
		e.layer = value
	case 340:
		e.imageHandle = value
	case 62:
		if value == "1" {
			e.color = 0xff0000
		}
	case 420:
		n, err := strconv.Atoi(value)
		if err != nil || n < 0 || n > 0xffffff {
			return false
		}
		e.color = n
	case 370:
		n, err := strconv.Atoi(value)
		if err != nil {
			return false
		}
		e.weight = n
	case 10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 40, 50, 70, 71, 92:
		n, err := strconv.ParseFloat(value, 64)
		if err != nil || math.IsInf(n, 0) || math.IsNaN(n) {
			return false
		}
		e.fields[code] = n
		// A HATCH starts with the elevation point. Only its loop
		// coordinates (following code 92) belong to the shape.
		if e.kind == "HATCH" && e.fields[92] == 0 {
			break
		}
		if e.kind == "WIPEOUT" {
			if code == 14 {
				e.x = append(e.x, e.fields[10]+(n+.5)*e.fields[11])
			}
			if code == 24 {
				e.y = append(e.y, e.fields[20]+(.5-n)*e.fields[22])
			}
		} else {
			if code == 10 {
				e.x = append(e.x, n)
			}
			if code == 20 {
				e.y = append(e.y, n)
			}
		}
	}
	return true
}

func vectorNumber(n float64) string {
	return num(math.Round(n*1e5) / 1e5)
}
func (e *vectorEntity) render(b *strings.Builder, h float64, images *[]previewImage) bool {
	if e.layer == "SP_HIDDEN" {
		return true
	}
	if len(e.x) != len(e.y) {
		return false
	}
	f := e.fields
	n := vectorNumber
	pt := func(x, y float64) string { return n(x) + " " + n(h-y) }
	p := func(i int) string { return pt(f[i], f[i+10]) }
	hex := strconv.FormatInt(int64(e.color), 16)
	color := "#" + strings.Repeat("0", 6-len(hex)) + hex
	stroke := " stroke=\"" + color + "\" stroke-width=\"" + n(max(.1, float64(e.weight)/100)) + "\""
	dash := ""
	switch e.line {
	case "SP_DASH", "DASHED2":
		dash = "1.5 .75"
	case "SP_DASH_2", "DASHED":
		dash = "2.7 1.2"
	case "SP_DOT_5", "DOT2":
		dash = "0 .8"
	case "SP_DOT_6", "DOT":
		dash = "0 1.5"
	}
	if dash != "" {
		stroke += ` stroke-dasharray="` + dash + `"`
	}
	fill := ` fill="` + color + `"`
	path := func(points, style string) { b.WriteString(`<path d="M` + points + `"` + style + `/>`) }
	switch e.kind {
	case "LINE":
		path(p(10)+" L"+p(11), stroke)
	case "CIRCLE", "HATCH", "WIPEOUT", "LWPOLYLINE":
		style := stroke
		if e.kind == "WIPEOUT" {
			style = ` fill="white"`
		} else if e.kind == "HATCH" {
			style = fill
		}
		if e.kind == "CIRCLE" || (e.kind == "HATCH" && f[92] == 1) {
			b.WriteString(`<circle cx="` + n(f[10]) + `" cy="` + n(h-f[20]) + `" r="` + n(f[40]) + `"` + style + `/>`)
			break
		}
		if len(e.x) < 2 {
			return false
		}
		b.WriteString(`<path d="M`)
		for i, x := range e.x {
			if i != 0 {
				b.WriteByte(' ')
			}
			b.WriteString(pt(x, e.y[i]))
		}
		if e.kind != "LWPOLYLINE" || int(f[70])&1 != 0 {
			b.WriteByte('Z')
		}
		b.WriteString(`"` + style + `/>`)
	case "SOLID":
		path(p(10)+" "+p(11)+" "+p(13)+" "+p(12)+"Z", fill)
	case "SPLINE":
		if !cubicChain(len(e.x)) {
			return false
		}
		point := func(i int) string { return pt(e.x[i], e.y[i]) }
		b.WriteString(`<path d="M` + point(0))
		for i := 1; i < len(e.x); i += 3 {
			b.WriteString(" C" + point(i) + " " + point(i+1) + " " + point(i+2))
		}
		b.WriteString(`"` + stroke + `/>`)
	case "TEXT":
		width := math.Hypot(f[11]-f[10], f[21]-f[20])
		transform := "translate(" + p(10) + ") rotate(" + n(-f[50]) + ")"
		if int(f[71])&4 != 0 {
			transform += " scale(1 -1)"
		}
		font := ""
		if e.style == "SP_ARIAL_1" || e.style == "SP_ARIAL_3" {
			font += ` font-weight="bold"`
		}
		if e.style == "SP_ARIAL_2" || e.style == "SP_ARIAL_3" {
			font += ` font-style="italic"`
		}
		b.WriteString(`<text transform="` + transform + `" font-size="` + n(f[40]/.72) + `" textLength="` + n(width) + `" lengthAdjust="spacingAndGlyphs" xml:space="preserve"` + font + fill + `>` + xmlText(e.text) + `</text>`)
	case "IMAGE":
		// Reserve a crossed frame for an unsupported or over-budget BMP.
		u, v := Point{f[11] * f[13], f[21] * f[13]}, Point{f[12] * f[23], f[22] * f[23]}
		q := func(d Point) string { return pt(f[10]+d.X, f[20]+d.Y) }
		start := b.Len()
		path(p(10)+" "+q(u)+" "+q(u.add(v))+" "+q(v)+"Z M"+p(10)+" "+q(u.add(v))+" M"+q(u)+" "+q(v), ` stroke="#936029" stroke-dasharray="1 1" stroke-width=".3"`)
		// DXF uses a bottom-left origin. In SVG the top-left is origin+v,
		// the horizontal span is u and the downward span is -v, with Y flipped.
		matrix := n(u.X) + " " + n(-u.Y) + " " + n(-v.X) + " " + n(v.Y) + " " + q(v)
		*images = append(*images, previewImage{start: start, end: b.Len(), handle: e.imageHandle, matrix: matrix})
	default:
		return false
	}
	return true
}

func (d *drawing) previewSVG(limit int) string {
	svg, _ := d.previewWithImages(limit, &previewImageBudget{})
	return svg
}

func (d *drawing) previewVectors(limit int, images *[]previewImage) string {
	if d.count > maxPreviewEntities || d.ent.Len() > maxPreviewBytes || limit <= 0 {
		return ""
	}
	limit = min(limit, maxPreviewBytes)
	var b strings.Builder
	w, h := strconv.Itoa(d.sheet.W), strconv.Itoa(d.sheet.H)
	b.WriteString(`<svg xmlns="http://www.w3.org/2000/svg" width="` + w + `mm" height="` + h + `mm" viewBox="0 0 ` + w + " " + h + `" font-family="Arial,sans-serif" fill="none" stroke-linejoin="round" stroke-linecap="round"><rect width="100%" height="100%" fill="white"/>`)
	var e vectorEntity
	var line strings.Builder
	var start Point
	runs, ordinal := d.joinedLabels, 0
	flush := func() bool {
		if e.kind == "" {
			return true
		}
		ordinal++
		if len(runs) > 0 && ordinal >= runs[0].first {
			if e.kind != "TEXT" {
				return false
			}
			// Use the outer FIT endpoints for the complete source line.
			if ordinal == runs[0].first {
				start = Point{e.fields[10], e.fields[20]}
			}
			line.WriteString(e.text)
			if ordinal < runs[0].last {
				return true
			}
			e.fields[10], e.fields[20] = start.X, start.Y
			e.text = line.String()
			line.Reset()
			runs = runs[1:]
		}
		return e.render(&b, float64(d.sheet.H), images) && b.Len() <= limit
	}
	for s := d.ent.String(); len(s) > 0; {
		k, rest, ok := strings.Cut(s, "\r\n")
		if !ok {
			return ""
		}
		value, tail, ok := strings.Cut(rest, "\r\n")
		if !ok {
			return ""
		}
		s = tail
		code, err := strconv.Atoi(strings.TrimSpace(k))
		if err != nil {
			return ""
		}
		if code == 0 {
			if !flush() {
				return ""
			}
			e = vectorEntity{kind: value}
		} else if !e.read(code, value) {
			return ""
		}
	}
	if !flush() || len(runs) != 0 {
		return ""
	}
	b.WriteString("</svg>")
	if b.Len() > limit {
		return ""
	}
	return b.String()
}

const (
	maxPreviewImages     = 256
	maxPreviewImageBytes = 3 << 20
	maxPreviewPixels     = 4 << 20
	maxPreviewDimension  = 8192
	maxThumbnailWork     = 16 << 20 // source pixels, including discarded attempts
	maxThumbnailSide     = 800
	maxThumbnailBytes    = 2 << 20
)

// Count each placement, including repeats, across all sheets of one file.
type previewImageBudget struct {
	count, bytes, pixels, work int
}

type previewImage struct {
	start, end     int
	handle, matrix string
}

// Limit browser decoding to uncompressed BITMAPINFOHEADER images with
// complete palettes and no extra sections, profiles or trailing payloads.
// The original DXF bundle keeps all supported BMP variants.
func previewPixels(b []byte) int {
	if len(b) < 54 || i32(b, 14) != 40 || i32(b, 30) != 0 || !validBitmap(b) {
		return 0
	}
	w, h := i32(b, 18), i32(b, 22)
	if h < 0 {
		h = -h
	}
	if w > maxPreviewDimension || h > maxPreviewDimension {
		return 0
	}
	depth := int(binary.LittleEndian.Uint16(b[28:]))
	colors := 0
	if depth <= 8 {
		colors = 1 << depth
	}
	if n := i32(b, 46); n != 0 && n != colors {
		return 0
	}
	at := 54 + 4*colors
	stride := (w*depth + 31) / 32 * 4
	if i32(b, 10) != at || at+stride*h != len(b) {
		return 0
	}
	return w * h
}

type thumbnailBuffer struct{ bytes.Buffer }

func (p *thumbnailBuffer) Write(data []byte) (int, error) {
	if len(data) > maxThumbnailBytes-p.Len() {
		return 0, io.ErrShortWrite
	}
	return p.Buffer.Write(data)
}

// Input is validated BI_RGB with BGR or BGRX samples. Read directly from
// BMP rows, without allocating a full-size RGBA copy. Area averaging keeps
// thin wires visible. Integer overlap weights sum to sw*sh per output pixel.
func previewThumbnail(b []byte) ([]byte, int) {
	sw, sh := i32(b, 18), i32(b, 22)
	bottomUp := sh > 0
	if !bottomUp {
		sh = -sh
	}
	step := int(b[28]) / 8
	stride := (step*sw + 3) &^ 3
	side := max(sw, sh, maxThumbnailSide)
	w := max(1, (sw*maxThumbnailSide+side/2)/side)
	h := max(1, (sh*maxThumbnailSide+side/2)/side)
	dst := image.NewRGBA(image.Rect(0, 0, w, h))
	area := int64(sw * sh)
	for y := 0; y < h; y++ {
		top, bottom := y*sh, (y+1)*sh
		for x := 0; x < w; x++ {
			left, right := x*sw, (x+1)*sw
			var red, green, blue int64
			for sy := top / h; sy*h < bottom; sy++ {
				dy := min(bottom, (sy+1)*h) - max(top, sy*h)
				row := sy
				if bottomUp {
					row = sh - 1 - sy
				}
				for sx := left / w; sx*w < right; sx++ {
					dx := min(right, (sx+1)*w) - max(left, sx*w)
					weight := int64(dx * dy)
					i := 54 + row*stride + sx*step
					red += int64(b[i+2]) * weight
					green += int64(b[i+1]) * weight
					blue += int64(b[i]) * weight
				}
			}
			i := (y*w + x) * 4
			dst.Pix[i] = byte((red + area/2) / area)
			dst.Pix[i+1] = byte((green + area/2) / area)
			dst.Pix[i+2] = byte((blue + area/2) / area)
			dst.Pix[i+3] = 255
		}
	}
	var buf thumbnailBuffer
	enc := png.Encoder{CompressionLevel: png.BestSpeed}
	if err := enc.Encode(&buf, dst); err != nil {
		return nil, 0
	}
	return buf.Bytes(), w * h
}

// Finish the vector preview first. An oversized bitmap can then be skipped
// without losing the rest of the sheet or changing the original draw order.
func (d *drawing) previewWithImages(limit int, budget *previewImageBudget) (svg string, skipped int) {
	var images []previewImage
	limit = min(limit, maxPreviewBytes)
	svg = d.previewVectors(limit, &images)
	skipped = d.nimages
	if svg == "" || len(images) == 0 || budget.count >= maxPreviewImages {
		return svg, skipped
	}
	byHandle := make(map[string][]byte, len(d.defs))
	for _, def := range d.defs {
		byHandle[def.handle] = d.bitmaps[def.name]
	}
	var out strings.Builder
	start, left := 0, limit-len(svg)
	for _, img := range images {
		if budget.count >= maxPreviewImages {
			break
		}
		raw := byHandle[img.handle]
		pixels := previewPixels(raw)
		if pixels == 0 {
			continue
		}
		format := "bmp"
		if len(raw) > 64<<10 && (raw[28] == 24 || raw[28] == 32) {
			if pixels > maxThumbnailWork-budget.work {
				continue
			}
			budget.work += pixels
			raw, pixels = previewThumbnail(raw)
			format = "png"
		}
		if pixels == 0 || budget.pixels+pixels > maxPreviewPixels || budget.bytes+len(raw) > maxPreviewImageBytes {
			continue
		}
		head := `<image width="1" height="1" preserveAspectRatio="none" transform="matrix(` + img.matrix + `)" href="data:image/` + format + `;base64,`
		const tail = `"/>`
		// Replace the entire placeholder. Drawing a bitmap on top of it
		// would leave half of the dashed border visible outside the image.
		size := len(head) + base64.StdEncoding.EncodedLen(len(raw)) + len(tail) - (img.end - img.start)
		if size > left {
			continue
		}
		out.WriteString(svg[start:img.start])
		start = img.end
		out.WriteString(head)
		// strings.Builder writes cannot fail. Stream directly into it to
		// avoid a second full-size copy of the base64 data in WASM memory.
		enc := base64.NewEncoder(base64.StdEncoding, &out)
		_, _ = enc.Write(raw)
		_ = enc.Close()
		out.WriteString(tail)
		budget.bytes += len(raw)
		budget.pixels += pixels
		budget.count++
		left -= size
		skipped--
	}
	if start == 0 {
		return svg, skipped
	}
	out.WriteString(svg[start:])
	return out.String(), skipped
}
