package main

import (
	"fmt"
	"runtime"
	"strings"
	"unicode/utf8"
)

// Keep one prefix for every sheet in a batch. Reserve enough space for
// the largest sheet number, the collision suffix and the extension.
func outputPrefix(base string, trial, sheets int) string {
	retry := ""
	if trial > 1 {
		retry = fmt.Sprintf(" (%d)", trial)
	}
	room := 255 - len(".dxf") - len(retry)
	if sheets > 1 {
		room -= len(fmt.Sprintf("_%03d", sheets))
	}
	return fitFilenameStem(base, room, runtime.GOOS == "windows") + retry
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
