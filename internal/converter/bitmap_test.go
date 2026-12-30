package converter

import (
	"bytes"
	"encoding/binary"
	"io"
	"testing"
)

func bitmapFixture(depth, compression, width, height, palette int, pixels []byte) []byte {
	at := 54 + 4*palette
	b := make([]byte, at+len(pixels))
	copy(b, fixturePixel()[:54])
	for k, v := range map[int]int{2: len(b), 10: at, 18: width, 22: height, 30: compression, 34: len(pixels), 46: palette} {
		binary.LittleEndian.PutUint32(b[k:], uint32(v))
	}
	binary.LittleEndian.PutUint16(b[28:], uint16(depth))
	copy(b[at:], pixels)
	return b
}

func TestBMPBoundaries(t *testing.T) {
	for _, d := range []int{1, 4, 8, 16, 24, 32} {
		for _, width := range []int{1, 2, 3, 4, 7, 8, 9, 31, 32, 33, 100000} {
			stride := (width*d + 31) / 32 * 4
			n := 0
			if d <= 8 {
				n = 1 << d
			}
			good := bitmapFixture(d, 0, width, -2, n, make([]byte, stride*2))
			bad := bitmapFixture(d, 0, width, 2, n, make([]byte, stride*2-1))
			if !validBitmap(good) || validBitmap(bad) {
				t.Fatalf("stride %d, depth %d", stride, d)
			}
		}
	}
	for _, tc := range []struct{ offset, n int }{{2, 99}, {10, 53}, {10, 58}, {14, 124}, {18, 100000}, {22, 0}, {26, 0}, {28, 12}, {28, 8}, {30, 5}, {34, 5}, {46, 1}} {
		b := fixturePixel()
		binary.LittleEndian.PutUint32(b[tc.offset:], uint32(tc.n))
		if validBitmap(b) {
			t.Errorf("bad field accepted at %d = %d", tc.offset, tc.n)
		}
	}
	b := bitmapFixture(16, 3, 2, 1, 3, make([]byte, 4))
	copy(b[46:], fixtureInt(0))
	copy(b[54:], fixtureJoin(fixtureInt(0xf800), fixtureInt(0x07e0), fixtureInt(0x001f)))
	if !validBitmap(b) {
		t.Fatal("valid RGB565")
	}
	for _, mask := range []int{0, 0x0020, 0xe800, 0x10000} {
		copy(b[54:], fixtureInt(mask))
		if validBitmap(b) {
			t.Errorf("channel mask %x", mask)
		}
	}
}

func TestBMPRLE(t *testing.T) {
	for _, tc := range []struct {
		depth int
		data  []byte
		good  bool
	}{
		{8, []byte{3, 1, 0, 0, 0, 3, 1, 0, 1, 0, 0, 1}, true},
		{4, []byte{0, 3, 0x10, 0x10, 0, 1}, true},
		{4, []byte{0, 2, 1, 1, 2, 0x10, 0, 1}, true},
		{4, []byte{3, 1}, false},
		{8, []byte{0, 3, 1, 0, 1, 0, 1}, false},
		{8, []byte{4, 1, 0, 1}, false},
		{8, []byte{0, 2, 0, 2, 0, 1}, false},
		{8, []byte{0, 2, 1}, false},
		{4, []byte{0, 0, 0, 0, 0, 0, 0, 1}, false},
	} {
		b := bitmapFixture(tc.depth, 8/tc.depth, 3, 2, 2, tc.data)
		if validBitmap(b) != tc.good {
			t.Errorf("RLE%d %v", tc.depth, tc.data)
		}
	}
}

func TestBMPRasterFrame(t *testing.T) {
	bmp := fixturePixel()
	img := fixtureJoin(fixtureHeader(9), fixtureFloats(1, 1, 2, 2, 3, 3, 4, 4), fixtureZlib(t, fixtureJoin(fixtureInt(len(bmp)), bmp)), make([]byte, 4))
	d := testDrawing(t, img)
	if err := d.emit(io.Discard); err == nil {
		t.Fatal("collinear image spans")
	}
}

func FuzzBitmap(f *testing.F) {
	f.Add(fixturePixel())
	f.Add(bitmapFixture(4, 2, 3, 2, 2, []byte{0, 3, 0x10, 0x10, 0, 1}))
	f.Fuzz(func(t *testing.T, b []byte) {
		if validBitmap(b) && (!bytes.HasPrefix(b, []byte("BM")) || i32(b, 2) != len(b)) {
			t.Fatal("inconsistent header")
		}
	})
}
