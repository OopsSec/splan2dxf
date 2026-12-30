package converter

import "math"

// Approximation from a vendor-viewer chart with five sizes and four
// pen widths. The size byte scales both arrow arms and round ends.
func markerSize(o *Item) (width, unit float64) {
	width = max(.1, float64(i32(o.Raw, 3))/10)
	scale := 1.0
	switch o.Tail[7] {
	case 0:
		scale = .5
	case 1:
		scale = .7
	case 3:
		scale = 1.42
	case 4:
		scale = 2
	}
	return width, (width + .1) * scale
}

// The endpoint tangent points into the path.
func (d *drawing) marker(o *Item, code byte, side int, tip, u Point) error {
	width, unit := markerSize(o)
	t := &d.ent
	v := u.normal()
	r := 2 * unit
	center := tip.add(u.mul(r))
	// Hollow ends must hide the line under them. Put both parts on the
	// same layer, so switching markers off also switches off their masks.
	outline := func(pts []Point, role string) error {
		if err := d.maskFor(o, pts, "SP_MARK", "marker_mask", side); err != nil {
			return err
		}
		d.start("LWPOLYLINE", "SP_MARK", o, false)
		t.put(100, "AcDbPolyline", 90, len(pts), 70, 1)
		for _, p := range pts {
			t.xy(10, p)
		}
		d.end(o, role, side)
		return nil
	}
	solid := func(a, b, c, e Point, role string) {
		d.start("SOLID", "SP_MARK", o, false)
		t.put(100, "AcDbTrace")
		t.xyz(10, a)
		t.xyz(11, b)
		t.xyz(12, c)
		t.xyz(13, e)
		d.end(o, role, side)
	}
	switch code {
	case 1, 2, 3, 11, 12:
		length := 6.8 * unit
		base := tip.add(u.mul(length))
		role := "arrow"
		if code == 11 || code == 12 {
			tip, base = base, tip
			role = "reverse_arrow"
		}
		half := v.mul(1.8 * unit)
		b, c := base.add(half), base.sub(half)
		if code == 3 {
			// Two strokes meet at the tip. The shaft stays visible.
			d.start("LWPOLYLINE", "SP_MARK", o, false)
			t.put(100, "AcDbPolyline", 90, 3, 70, 0)
			t.xy(10, b)
			t.xy(10, tip)
			t.xy(10, c)
			d.end(o, role, side)
			return nil
		}
		if code == 1 || code == 12 {
			return outline([]Point{tip, b, c}, "open_"+role)
		}
		solid(tip, b, c, c, role)
	case 4:
		var ring [32]Point
		for i := range ring {
			sin, cos := math.Sincos(2 * math.Pi * float64(i) / float64(len(ring)))
			ring[i] = center.add(Point{cos * r, sin * r})
		}
		if err := d.maskFor(o, ring[:], "SP_MARK", "marker_mask", side); err != nil {
			return err
		}
		d.start("CIRCLE", "SP_MARK", o, false)
		t.put(100, "AcDbCircle")
		t.xyz(10, center)
		t.put(40, r)
		d.end(o, "open_circle", side)
	case 5:
		// A filled disk includes the outer half of the pen stroke.
		d.disk(o, center, r+width/2, "SP_MARK", "dot_end", side)
	case 6, 7, 8, 9:
		a, b := u.mul(r), v.mul(r)
		// The diamond joins the midpoints of the square's edges.
		shape := "diamond"
		quad := []Point{center.sub(a), center.sub(b), center.add(a), center.add(b)}
		if code == 8 || code == 9 {
			shape = "square"
			quad = []Point{center.sub(a).sub(b), center.add(a).sub(b),
				center.add(a).add(b), center.sub(a).add(b)}
		}
		if code == 6 || code == 8 {
			return outline(quad, "open_"+shape)
		}
		// The DXF SOLID vertex order swaps the last two corners.
		solid(quad[0], quad[1], quad[3], quad[2], "filled_"+shape)
	case 10:
		d.start("LINE", "SP_MARK", o, false)
		t.put(100, "AcDbLine")
		t.xyz(10, tip.add(v.mul(r)))
		t.xyz(11, tip.sub(v.mul(r)))
		d.end(o, "bar", side)
	}
	return nil
}
