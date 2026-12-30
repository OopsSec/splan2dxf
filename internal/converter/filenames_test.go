package converter

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
	"unicode/utf16"
	"unicode/utf8"
)

func TestFilenameStemUnits(t *testing.T) {
	for _, tc := range []struct {
		stem          string
		room          int
		unix, windows string
	}{
		{"abc", 3, "abc", "abc"},
		{"AБC", 2, "A", "AБ"},
		{"AБC", 3, "AБ", "AБC"},
		{"A🔧B", 2, "A", "A"},
		{"A🔧B", 3, "A", "A🔧"},
		{"A🔧B", 5, "A🔧", "A🔧B"},
		{"ёж", 0, "", ""},
	} {
		for windows, want := range map[bool]string{false: tc.unix, true: tc.windows} {
			got := fitFilenameStem(tc.stem, tc.room, windows)
			if got != want || !utf8.ValidString(got) {
				t.Errorf("stem %q, budget %d, Windows %t: got %q, want %q", tc.stem, tc.room, windows, got, want)
			}
		}
	}
}

func TestFilenamePrefixReservation(t *testing.T) {
	for _, tc := range []struct {
		trial, sheets, stemLen int
		suffix                 string
	}{
		{1, 1, 250, ""}, {2, 1, 247, " (2)"}, {12, 1, 246, " (12)"},
		{1, 2, 247, ""}, {2, 2, 243, " (2)"}, {1, 999, 247, ""},
		{1, 1000, 246, ""}, {9999, 10000, 238, " (9999)"},
	} {
		base := strings.Repeat("x", 250)
		got := outputPrefix(base, ".dxf", tc.trial, tc.sheets)
		if want := base[:tc.stemLen] + tc.suffix; got != want {
			t.Errorf("trial %d, sheets %d: got length %d, want %d", tc.trial, tc.sheets, len(got), len(want))
		}
		if got := outputPrefix("Модуль 🔧", ".dxf", tc.trial, tc.sheets); got != "Модуль 🔧"+tc.suffix {
			t.Errorf("ordinary stem changed: %q", got)
		}
	}
}

func TestFilenameUnicodeBoundary(t *testing.T) {
	base := strings.Repeat("Щ🔧", 90)
	name := outputPrefix(base, ".dxf", 2, 10000) + "_10000.dxf"
	units := len(name)
	if runtime.GOOS == "windows" {
		units = len(utf16.Encode([]rune(name)))
	}
	if units > 255 || units < 252 || !utf8.ValidString(name) || !strings.HasSuffix(name, " (2)_10000.dxf") {
		t.Fatalf("invalid output component, length %d: %q", units, name)
	}
}

// Check the real collision loop. A pre-existing later sheet must reserve
// the entire batch, even when truncation changes the stem on each retry.
func TestFilenameCollisionAtLimit(t *testing.T) {
	root := t.TempDir()
	base := strings.Repeat("x", 250)
	for _, sheets := range []int{1, 2} {
		t.Run(fmt.Sprint(sheets), func(t *testing.T) {
			for trial := 1; trial <= 3; trial++ {
				files, _, err := english.names(root, base, ".dxf", sheets, 1)
				if err != nil {
					t.Fatal(err)
				}
				if len(files) != sheets {
					t.Fatalf("got %d names instead of %d", len(files), sheets)
				}
				for i, path := range files {
					want := outputPrefix(base, ".dxf", trial, sheets)
					if sheets > 1 {
						want += fmt.Sprintf("_%03d", i+1)
					}
					want += ".dxf"
					if filepath.Base(path) != want || len(want) > 255 {
						t.Fatalf("unexpected output %q", path)
					}
				}
				f, err := os.OpenFile(files[sheets-1], os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
				if err != nil {
					t.Fatal(err)
				}
				if err := f.Close(); err != nil {
					t.Fatal(err)
				}
			}
		})
	}
}

func TestWindowsExtendedMovePaths(t *testing.T) {
	long := strings.Repeat("путь\\", 60) + "лист.dxf"
	for from, to := range map[string]string{
		`C:\work\x.dxf`:        `C:\work\x.dxf`,
		`C:\` + long:           `\\?\C:\` + long,
		`\\host\share\` + long: `\\?\UNC\host\share\` + long,
		`\\?\C:\` + long:       `\\?\C:\` + long,
		long:                   long,
	} {
		if got := extendedMovePath(from); got != to {
			t.Fatalf("unexpected path prefix in %q", got)
		}
	}
}
