package main

import (
	"bytes"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

const title = "sPlan 8 → DXF"
const version = "1.1.1"

type result struct {
	files        []string
	bitmaps      int
	count, texts int
	notes        map[string]int
}
type staged struct {
	src, dest string
	image     bool
}

func (l language) load(path string) ([]byte, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	info, err := f.Stat()
	if err != nil {
		return nil, err
	}
	if !info.Mode().IsRegular() {
		return nil, errors.New(l.tr(msgRegular))
	}
	if info.Size() > splMaxInput {
		return nil, errors.New(l.tr(msgInputSize))
	}
	return io.ReadAll(io.LimitReader(f, splMaxInput+1))
}
func (l language) names(root, base string, n int) ([]string, error) {
	for trial := 1; trial < 10000; trial++ {
		prefix := outputPrefix(base, trial, n)
		files := make([]string, 0, n)
		for i := 1; i <= n; i++ {
			suffix := ""
			if n > 1 {
				suffix = fmt.Sprintf("_%03d", i)
			}
			path := filepath.Join(root, prefix+suffix+".dxf")
			_, e := os.Lstat(path)
			if e == nil {
				break
			}
			if !errors.Is(e, os.ErrNotExist) {
				return nil, e
			}
			files = append(files, path)
		}
		if len(files) == n {
			return files, nil
		}
	}
	return nil, errors.New(l.tr(msgNoName))
}
func savePage(path string, d *drawing) error {
	f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0644)
	if err != nil {
		return err
	}
	defer f.Close()
	if err = d.emit(f); err != nil {
		return err
	}
	if err = f.Sync(); err != nil {
		return err
	}
	return f.Close()
}
func convert(path, dir string) (result, error) {
	return systemLanguage().convert(path, dir)
}
func (l language) convert(path, dir string) (res result, err error) {
	if !strings.EqualFold(filepath.Ext(path), ".spl8") {
		return res, errors.New(l.tr(msgBadExtension))
	}
	data, err := l.load(path)
	if err != nil {
		return res, err
	}
	pages, err := l.parseSPL(data)
	if err != nil {
		return res, err
	}
	if dir == "" {
		dir = filepath.Dir(path)
	}
	if err = os.MkdirAll(dir, 0755); err != nil {
		return res, err
	}
	base := strings.TrimSuffix(filepath.Base(path), filepath.Ext(path))
	if base == "" {
		base = "sPlan"
	}
	paths, err := l.names(dir, base, len(pages))
	if err != nil {
		return res, err
	}
	tmp, err := os.MkdirTemp(dir, ".sp8-")
	if err != nil {
		return res, fmt.Errorf(l.tr(msgNoWrite), err)
	}
	defer os.RemoveAll(tmp)
	bitmaps := map[string][]byte{}
	res.notes = map[string]int{}
	var queue []staged
	for i, sheet := range pages {
		d := &drawing{lang: l, sheet: sheet, next: 255, bitmaps: bitmaps, warnings: res.notes}
		name := filepath.Join(tmp, fmt.Sprintf("%d.tmp", i))
		if e := savePage(name, d); e != nil {
			return res, fmt.Errorf(l.tr(msgSheetError), i+1, e)
		}
		queue = append(queue, staged{name, paths[i], false})
		res.count += d.count
		res.texts += d.ntext
	}
	// Copy raster payloads beside the DXF. Do not overwrite names that were
	// already there. Identical images shared by several sheets are written once.
	for name, content := range bitmaps {
		target := filepath.Join(dir, name)
		if _, e := os.Lstat(target); e == nil {
			prev, e := l.load(target)
			if e == nil && bytes.Equal(content, prev) {
				continue
			}
			return res, fmt.Errorf(l.tr(msgImageName), name)
		} else if !errors.Is(e, os.ErrNotExist) {
			return res, e
		}
		source := filepath.Join(tmp, name)
		if e := os.WriteFile(source, content, 0644); e != nil {
			return res, e
		}
		queue = append(queue, staged{source, target, true})
	}
	// Publish only after all pages are converted. On a failure roll back only
	// files created by this call, never someone else's file or an edited DXF.
	type ownFile struct {
		path string
		info os.FileInfo
	}
	var committed []ownFile
	for _, file := range queue {
		info, e := os.Stat(file.src)
		if e == nil {
			e = publish(file.src, file.dest)
		}
		if e != nil {
			for _, c := range committed {
				now, se := os.Stat(c.path)
				if se == nil && os.SameFile(c.info, now) && now.Size() == c.info.Size() && now.ModTime().Equal(c.info.ModTime()) {
					os.Remove(c.path)
				}
			}
			return res, fmt.Errorf(l.tr(msgSaveError), file.dest, e)
		}
		committed = append(committed, ownFile{file.dest, info})
	}
	res.files = paths
	res.bitmaps = len(bitmaps)
	return res, nil
}
func (l language) expand(paths []string) ([]string, []string) {
	var list, problems []string
	seen := map[string][]string{}
	add := func(p string) {
		// Explorer may pass the same file with different casing as well
		// as its parent folder. Preserve distinct files on case-sensitive
		// volumes, checking identities only on a potential collision.
		key := strings.ToUpper(p)
		for _, prior := range seen[key] {
			if prior == p {
				return
			}
			a, ea := os.Stat(prior)
			b, eb := os.Stat(p)
			if ea == nil && eb == nil && os.SameFile(a, b) {
				return
			}
		}
		seen[key] = append(seen[key], p)
		list = append(list, p)
	}
	for _, p := range paths {
		name, err := filepath.Abs(p)
		if err != nil {
			problems = append(problems, l.pathError(err))
			continue
		}
		info, err := os.Stat(name)
		if err != nil {
			problems = append(problems, l.pathError(err))
			continue
		}
		if !info.IsDir() {
			add(name)
			continue
		}
		entries, err := os.ReadDir(name)
		if err != nil {
			problems = append(problems, l.pathError(err))
			continue
		}
		hits := 0
		for _, e := range entries {
			if e.Type().IsRegular() && strings.EqualFold(filepath.Ext(e.Name()), ".spl8") {
				hits++
				add(filepath.Join(name, e.Name()))
			}
		}
		if hits == 0 {
			problems = append(problems, fmt.Sprintf(l.tr(msgEmptyFolder), name))
		}
	}
	return list, problems
}
func (l language) first(lines []string, n int) string {
	if len(lines) <= n {
		return strings.Join(lines, "\r\n")
	}
	return strings.Join(lines[:n], "\r\n") + fmt.Sprintf(l.tr(msgMore), len(lines)-n)
}
func compact(s string) string {
	r := []rune(s)
	if len(r) > 600 {
		return string(r[:280]) + "…" + string(r[len(r)-280:])
	}
	return s
}
func run(args []string) int {
	return runWithStreams(args, os.Stdout, os.Stderr)
}

func runWithStreams(args []string, stdout, stderr io.Writer) int {
	l := systemLanguage()
	opts := flag.NewFlagSet("SPlan8ToDXF", flag.ContinueOnError)
	opts.SetOutput(io.Discard)
	quiet := opts.Bool("quiet", false, l.tr(msgQuiet))
	dest := opts.String("o", "", l.tr(msgOutputFolder))
	ver := opts.Bool("version", false, l.tr(msgVersionFlag))
	requested := opts.String("lang", "auto", l.tr(msgLangFlag))
	help := opts.Bool("help", false, l.tr(msgHelpFlag))
	opts.BoolVar(help, "h", false, l.tr(msgHelpFlag))
	message := func(s string, bad bool) {
		if *quiet {
			if bad {
				fmt.Fprintln(stderr, s)
			} else {
				fmt.Fprintln(stdout, s)
			}
		} else {
			l.notify(title, s, bad)
		}
	}
	parseErr := opts.Parse(args)
	l, valid := selectedLanguage(*requested, l)
	if !valid {
		message(l.tr(msgBadLanguage), true)
		return 2
	}
	if parseErr != nil || *help {
		usage := l.help(filepath.Base(os.Args[0]))
		if parseErr != nil {
			message(l.tr(msgOptions)+"\r\n\r\n"+usage, true)
			return 2
		}
		message(usage, false)
		return 0
	}
	if *ver {
		message(title+"   "+version+l.tr(msgAbout), false)
		return 0
	}
	paths := opts.Args()
	if len(paths) == 0 {
		if *quiet {
			message(l.tr(msgMissingFile), true)
			return 2
		}
		var err error
		paths, err = l.pickFiles()
		if err != nil {
			message(err.Error(), true)
			return 1
		}
		if len(paths) == 0 {
			return 0
		}
	}
	if *dest != "" {
		abs, e := filepath.Abs(*dest)
		if e != nil {
			message(e.Error(), true)
			return 1
		}
		*dest = abs
	}
	files, problems := l.expand(paths)
	var created []string
	warn := map[string]int{}
	nimg, nfiles, total, labels := 0, 0, 0, 0
	for _, file := range files {
		r, e := l.convert(file, *dest)
		if e != nil {
			problems = append(problems, compact(filepath.Base(file)+" — "+e.Error()))
			continue
		}
		nfiles++
		created = append(created, r.files...)
		nimg += r.bitmaps
		total += r.count
		labels += r.texts
		for why, n := range r.notes {
			warn[why] += n
		}
	}
	var parts []string
	if len(created) == 1 {
		parts = append(parts, l.tr(msgSaved)+compact(created[0]))
	} else if len(created) > 1 {
		parts = append(parts, fmt.Sprintf(l.tr(msgBatchSummary), nfiles, len(created))+l.first(created, 5))
	}
	if len(created) > 0 {
		parts = append(parts, fmt.Sprintf(l.tr(msgCounts), total, labels))
	}
	if nimg > 0 {
		parts = append(parts, l.tr(msgKeepImages))
	}
	if len(warn) > 0 {
		var lines []string
		for why, n := range warn {
			lines = append(lines, fmt.Sprintf("%s (%d)", why, n))
		}
		sort.Strings(lines)
		parts = append(parts, l.tr(msgReview)+l.first(lines, 5))
	}
	if len(problems) > 0 {
		parts = append(parts, l.tr(msgProblems)+l.first(problems, 4))
	}
	message(strings.Join(parts, "\r\n\r\n"), len(problems) > 0)
	if len(problems) > 0 {
		return 1
	}
	return 0
}
func main() { os.Exit(run(os.Args[1:])) }
