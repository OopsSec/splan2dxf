package converter

import "encoding/binary"

// Validate the DIB before publishing it as a separate file. Checking just the
// outer zlib stream is insufficient: the BMP itself may still be truncated.
// No allocations depend on the dimensions declared in the bitmap.
func validBitmap(b []byte) bool {
	if len(b) < 54 || string(b[:2]) != "BM" || i32(b, 2) != len(b) {
		return false
	}
	at, dib := i32(b, 10), i32(b, 14)
	switch dib {
	case 40, 52, 56, 108, 124:
	default:
		return false
	}
	minimum := 14 + dib
	if at < minimum || at >= len(b) || binary.LittleEndian.Uint16(b[26:]) != 1 {
		return false
	}
	w, h := i32(b, 18), i32(b, 22)
	if w < 1 || w > 100000 || h == 0 || h < -100000 || h > 100000 {
		return false
	}
	depth := int(binary.LittleEndian.Uint16(b[28:]))
	compression, size, colors := i32(b, 30), i32(b, 34), i32(b, 46)
	if colors < 0 || size < 0 || size > len(b)-at {
		return false
	}
	switch depth {
	case 1, 4, 8:
		if colors > 1<<depth {
			return false
		}
		if colors == 0 {
			colors = 1 << depth
		}
	case 16, 24, 32:
	default:
		return false
	}
	switch compression {
	case 0: // BI_RGB
	case 1, 2: // BI_RLE8, BI_RLE4
		if h < 0 || depth*compression != 8 || size == 0 {
			return false
		}
	case 3, 6: // BI_BITFIELDS, BI_ALPHABITFIELDS
		if depth != 16 && depth != 32 {
			return false
		}
		masks := 3
		if compression == 6 {
			masks = 4
		}
		if dib == 40 {
			minimum += 4 * masks
		}
		if minimum < 54+4*masks || minimum > at {
			return false
		}
		var used uint32
		for i := 0; i < masks; i++ {
			mask := binary.LittleEndian.Uint32(b[54+i*4:])
			if mask == 0 || mask>>depth != 0 || mask&used != 0 {
				return false
			}
			// The runs of set bits in a channel mask must be contiguous.
			if (mask+(mask&-mask))&mask != 0 {
				return false
			}
			used |= mask
		}
	default:
		return false
	}
	if colors > (at-minimum)/4 {
		return false
	}
	if compression == 1 || compression == 2 {
		return validRLE(b[at:at+size], w, h, depth)
	}
	if h < 0 {
		h = -h
	}
	// BMP scanlines are DWORD-aligned, including indexed pixel formats.
	stride := (w*depth + 31) / 32 * 4
	return h <= (len(b)-at)/stride && (size == 0 || h <= size/stride)
}

// Walk commands without expanding the bitmap. Both Windows RLE formats
// use two-byte absolute run alignment and the same three escape commands.
func validRLE(data []byte, width, height, depth int) bool {
	x, y := 0, 0
	for len(data) >= 2 {
		n, value := int(data[0]), int(data[1])
		data = data[2:]
		if n == 0 {
			switch value {
			case 0:
				x, y = 0, y+1
				if y > height {
					return false
				}
				continue
			case 1:
				return true
			case 2:
				if len(data) < 2 {
					return false
				}
				x += int(data[0])
				y += int(data[1])
				data = data[2:]
			default:
				n = value
				span := (n*depth + 15) / 16 * 2
				if span > len(data) {
					return false
				}
				data = data[span:]
			}
		}
		x += n
		if y >= height || x > width {
			return false
		}
	}
	return false
}
