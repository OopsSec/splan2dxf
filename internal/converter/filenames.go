//go:build !js

package converter

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"unicode/utf8"
)

// On Unix, link/.. means the parent of the link's target. Abs and Join
// would collapse that pair before the OS ever sees it. Resolve only through
// the last .. so a source alias keeps its name and -o can create new folders.
func absolutePath(path string) (string, error) {
	if runtime.GOOS == "windows" || !strings.Contains("/"+path+"/", "/../") {
		return filepath.Abs(path)
	}
	if !filepath.IsAbs(path) {
		cwd, err := os.Getwd()
		if err != nil {
			return "", err
		}
		path = cwd + "/" + path
	}
	end := strings.LastIndex(path+"/", "/../") + len("/..")
	parent, err := filepath.EvalSymlinks(path[:end])
	if err != nil {
		return "", err
	}
	return filepath.Join(parent, path[end:]), nil
}

// Keep one prefix for every sheet in a batch. Reserve enough space for
// the largest sheet number, the collision suffix and the extension.
func outputPrefix(base, ext string, trial, sheets int) string {
	retry := ""
	if trial > 1 {
		retry = fmt.Sprintf(" (%d)", trial)
	}
	tag := ""
	if ext == ".xlsx" {
		tag = "_parts"
	}
	room := 255 - len(ext) - len(tag) - len(retry)
	if sheets > 1 {
		room -= len(fmt.Sprintf("_%03d", sheets))
	}
	return fitFilenameStem(base, room, runtime.GOOS == "windows") + tag + retry
}

// Common Unix filesystems count component bytes. Windows counts UTF-16
// code units. Never split a UTF-8 sequence or a UTF-16 surrogate pair.
func fitFilenameStem(s string, room int, windows bool) string {
	if len(s) <= room {
		return s
	}
	end := 0
	for end < len(s) {
		r, width := utf8.DecodeRuneInString(s[end:])
		units := width
		if windows {
			units = 1
			if r > 0xffff {
				units++
			}
		}
		if units > room {
			break
		}
		room -= units
		end += width
	}
	return s[:end]
}

// Win32's legacy path limit may still be enabled even when the application
// declares longPathAware. MoveFileW needs an extended absolute path then.
func extendedMovePath(path string) string {
	if len(path) < 248 || strings.HasPrefix(path, `\\?\`) || strings.HasPrefix(path, `\\.\`) {
		return path
	}
	if strings.HasPrefix(path, `\\`) {
		return `\\?\UNC\` + path[2:]
	}
	if len(path) > 2 && path[1] == ':' && path[2] == '\\' {
		return `\\?\` + path
	}
	return path
}

// In an Explorer-style OPENFILENAMEW selection, nFileOffset points inside
// the first UTF-16 string for a single path, and past its terminator for
// multiple filenames. Never interpret trailing buffer space as more paths.
func selectionParts(buf []uint16, offset int) [][]uint16 {
	first := slices.Index(buf, uint16(0))
	if first <= 0 {
		return nil
	}
	parts := [][]uint16{buf[:first]}
	if offset < first {
		return parts
	}
	if offset != first+1 {
		return nil
	}
	buf = buf[offset:]
	for {
		n := slices.Index(buf, uint16(0))
		if n < 0 || (n == 0 && len(parts) == 1) {
			return nil
		}
		if n == 0 {
			return parts
		}
		parts = append(parts, buf[:n])
		buf = buf[n+1:]
	}
}
