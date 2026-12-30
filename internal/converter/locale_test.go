package converter

import (
	"bytes"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"testing"
)

func TestMessageCatalog(t *testing.T) {
	placeholders := regexp.MustCompile(`%[0-9]*[A-Za-z%]`)
	for key, pair := range messages {
		en, ru := pair[english], pair[russian]
		if en == "" || ru == "" || en == ru {
			t.Errorf("translation missing for key %d: %q", key, pair)
		}
		if !slices.Equal(placeholders.FindAllString(en, -1), placeholders.FindAllString(ru, -1)) {
			t.Errorf("format mismatch for key %d: %q", key, pair)
		}
	}
	for _, l := range []language{english, russian} {
		parts := strings.Split(l.tr(msgFilter), "\x00")
		if len(parts) != 6 || parts[1] != "*.spl8;*.spl7" || parts[3] != "*.*" || parts[4] != "" || parts[5] != "" {
			t.Fatalf("invalid Win32 file filter: %q", parts)
		}
		if strings.ContainsRune(l.tr(msgPicker), 0) {
			t.Fatal("unexpected NUL in dialog title")
		}
	}
}

func TestSystemLanguageSelection(t *testing.T) {
	for id, want := range map[uint16]language{0: english, 0x0409: english, 0x0419: russian, 0x0819: russian, 0x0422: english} {
		if got := windowsLanguage(id); got != want {
			t.Errorf("LANGID %#x produced %v, want %v", id, got, want)
		}
	}
	for _, tc := range []struct {
		all, messages, lang string
		want                language
	}{
		{"", "", "", english},
		{"", "", "ru_RU.UTF-8", russian},
		{"", "RU-ru", "en_GB", russian},
		{"C", "ru_RU", "ru", english},
		{"", "fr_FR", "ru", english},
		{"ru@custom", "en", "C", russian},
		{"", "", "rune", english},
	} {
		env := map[string]string{"LC_ALL": tc.all, "LC_MESSAGES": tc.messages, "LANG": tc.lang}
		if got := envLanguage(func(k string) string { return env[k] }); got != tc.want {
			t.Errorf("locale %v produced %v, want %v", env, got, tc.want)
		}
	}
	for _, fallback := range []language{english, russian} {
		for flag, want := range map[string]language{"en": english, "ru": russian, "auto": fallback} {
			if l, ok := selectedLanguage(flag, fallback); !ok || l != want {
				t.Errorf("failed --lang %q", flag)
			}
		}
		for _, flag := range []string{"", "invalid", "es"} {
			if _, ok := selectedLanguage(flag, fallback); ok {
				t.Errorf("accepted --lang %q", flag)
			}
		}
	}
}

func TestLocalizedCLI(t *testing.T) {
	dir := t.TempDir()
	good := exampleSource(t, dir)
	bad := filepath.Join(dir, "fault.spl8")
	if err := os.WriteFile(bad, fixtureFile(fixtureSheet("A", 102, []byte{127})), 0600); err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct {
		args     []string
		status   int
		contains []string
	}{
		{[]string{"--lang", "ru", "--help"}, 0, []string{"Язык интерфейса", "--quiet", "--lang", "-o "}},
		{[]string{"--help", "--lang=en"}, 0, []string{"Interface language", "--quiet", "--lang", "-o "}},
		{[]string{"--version", "--lang=ru"}, 0, []string{version, "миллиметры"}},
		{[]string{"--lang", "en", "--version"}, 0, []string{version, "millimetres"}},
		{[]string{"--lang", "en", bad}, 1, []string{"Could not process", "Sheet 1", "0x", "unsupported object type 7F"}},
		{[]string{"--lang=ru", bad}, 1, []string{"Не удалось обработать", "лист 1", "0x", "неподдерживаемый тип объекта 7F"}},
		{[]string{"--lang", "en", good}, 0, []string{"Drawing saved", "Scale 1:1"}},
		{[]string{"--lang", "ru", good}, 0, []string{"Чертёж сохранён", "Масштаб 1:1"}},
		{[]string{"--lang=ru"}, 2, []string{"Не указан файл"}},
		{[]string{"--lang=en"}, 2, []string{"No .spl8 or .spl7 file specified"}},
		{[]string{"--lang=xx", good}, 2, []string{"--lang en", "--lang ru"}},
	} {
		var out, errOut bytes.Buffer
		status := runWithStreams(append([]string{"--quiet"}, tc.args...), &out, &errOut)
		if status != tc.status {
			t.Fatalf("%v returned %d, want %d", tc.args, status, tc.status)
		}
		expected, unexpected := out.String(), errOut.String()
		if status != 0 {
			expected, unexpected = unexpected, expected
		}
		if unexpected != "" {
			t.Fatalf("unexpected stream content: %q", unexpected)
		}
		for _, fragment := range tc.contains {
			if !strings.Contains(expected, fragment) {
				t.Errorf("%v: missing %q in %q", tc.args, fragment, expected)
			}
		}
	}
}

func TestLocaleIndependentDrawing(t *testing.T) {
	// Compare the actual DXF records, excluding generated timestamps and GUIDs.
	wire := fixtureLine()
	wire[11] = 4 // unknown line style generates a localized warning
	data := fixtureFile(fixtureSheet("Блок", 102, wire, fixturePart(), fixtureLabel(3, "Регулятор ΔU")))
	var previous string
	for _, l := range []language{english, russian} {
		pages, err := l.parseSPL(data)
		if err != nil {
			t.Fatal(err)
		}
		d := drawing{lang: l, sheet: pages[0], next: 255, warnings: map[string]int{}}
		if err := d.emit(io.Discard); err != nil {
			t.Fatal(err)
		}
		content := d.ent.String() + d.objects.String() + d.groups.String()
		if d.warnings[l.tr(msgLineStyle)] != 1 {
			t.Errorf("wrong warnings: %v", d.warnings)
		}
		if !strings.Contains(content, "Регулятор ΔU") || (previous != "" && previous != content) {
			t.Fatal("changing the language altered the exported records")
		}
		previous = content
	}
}

func TestInputGuidance(t *testing.T) {
	for _, l := range []language{english, russian} {
		for _, filename := range []string{"old.SPL", "old.sPl"} {
			_, err := l.convert(filename, "")
			if err == nil || err.Error() != l.tr(msgLegacyFile) {
				t.Fatalf("wrong extension diagnostic for %s: %v", filename, err)
			}
		}
		for data, key := range map[string]messageKey{
			"": msgEmptyInput, "\x07SPLAN71": msgLegacyFile, "\x07SPLAN60": msgLegacyFile,
			"\x07SPLAN7": msgSignature, "\x07SPLAN90": msgSignature, "\x07SPLAN7x": msgSignature,
		} {
			_, err := l.parseSPL([]byte(data))
			if err == nil || !strings.Contains(err.Error(), l.tr(key)) {
				t.Fatalf("wrong diagnostic for %q: %v", data, err)
			}
		}
	}
}
