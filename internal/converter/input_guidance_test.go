package converter

import (
	"strings"
	"testing"
)

func TestDownloadedFileGuidance(t *testing.T) {
	pointer := "version https://git-lfs.github.com/spec/v1\noid sha256:" + strings.Repeat("a1", 32) + "\nsize 50401\n"
	for _, tc := range []struct {
		data string
		want messageKey
	}{
		{"\n\n\n\n\n\n<!DOCTYPE html>\n<html lang=\"en\">", msgHTMLPage},
		{"\uFEFF \t\r\n<HtMl lang=\"de\">", msgHTMLPage},
		{"<html>", msgHTMLPage},
		{pointer, msgLFSPointer},
		{strings.ReplaceAll(pointer, "\n", "\r\n"), msgLFSPointer},
		{"<htmlx>", msgSignature},
		{"<!DOCTYPE html5>", msgSignature},
		{"\x00<html>", msgSignature},
		{strings.Repeat(" ", 256) + "<html>", msgSignature},
		{strings.Replace(pointer, "v1", "v10", 1), msgSignature},
		{"version https://git-lfs.github.com/spec/v1\n", msgSignature},
	} {
		for _, lang := range []language{english, russian} {
			sheets, err := lang.parseSPL([]byte(tc.data))
			if len(sheets) != 0 || err == nil || err.Error() != lang.tr(tc.want) {
				t.Errorf("input %q: got %v, want %s", tc.data, err, lang.tr(tc.want))
			}
		}
	}
}
