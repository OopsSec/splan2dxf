//go:build !js

package converter

import (
	"bufio"
	"bytes"
	"crypto/sha256"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"sort"
	"strconv"
	"strings"
)

const title = "sPlan 7 / 8 → DXF"
const version = "1.14.0"

type result struct {
	files        []string
	rasterPaths  []string
	bitmaps      int
	count, texts int
	notes        map[string]int
}
type staged struct {
	src, dest string
	info      os.FileInfo
	digest    []byte
}

func (l language) load(path string) ([]byte, error) {
	// Opening a FIFO can wait indefinitely for a writer. Check before
	// opening, then validate the handle as the directory entry may change.
	before, err := os.Stat(path)
	if err != nil {
		return nil, err
	}
	if !before.Mode().IsRegular() {
		return nil, errors.New(l.tr(msgRegular))
	}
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

// Sheet numbers remain one-based all the way from the command line to
// filenames and diagnostics. A nil selection means all sheets in each input.
func (l language) parseSheetSelection(spec string) ([]int, error) {
	// Bound both the input and the expanded ranges before opening any file.
	bad := errors.New(l.tr(msgSheetList))
	if len(spec) > 16*splMaxSheets {
		return nil, bad
	}
	spec = strings.TrimSpace(spec)
	if spec == "*" {
		return nil, nil
	}
	number := func(s string) int {
		n, err := strconv.ParseUint(strings.TrimSpace(s), 10, 16)
		if err != nil || n > splMaxSheets {
			return 0
		}
		return int(n)
	}
	var order []int
	var seen [splMaxSheets + 1]bool
	spec = strings.NewReplacer("–", "-", "—", "-").Replace(spec)
	for _, part := range strings.Split(spec, ",") {
		a, b, span := strings.Cut(part, "-")
		first := number(a)
		last := first
		if span {
			last = number(b)
		}
		if first == 0 || last == 0 {
			return nil, bad
		}
		step := 1
		if first > last {
			step = -1
		}
		for n := first; ; n += step {
			if seen[n] {
				return nil, fmt.Errorf(l.tr(msgSheetRepeat), n)
			}
			seen[n] = true
			order = append(order, n)
			if n == last {
				break
			}
		}
	}
	return order, nil
}

func allSheetNumbers(count int) []int {
	numbers := make([]int, count)
	for i := range numbers {
		numbers[i] = i + 1
	}
	return numbers
}

// ZIP and XLSX have one output per project. DXF exports need a common
// prefix for all sheets. Return the next trial to bound concurrent retries.
func (l language) names(root, base, ext string, n, trial int, selected ...int) ([]string, int, error) {
	if len(selected) == 0 {
		selected = allSheetNumbers(n)
	}
	digits := max(3, len(fmt.Sprint(n)))
	for ; trial < 10000; trial++ {
		prefix := outputPrefix(base, ext, trial, n)
		files := make([]string, 0, len(selected))
		for _, i := range selected {
			suffix := ""
			if n > 1 {
				suffix = fmt.Sprintf("_%0*d", digits, i)
			}
			path := filepath.Join(root, prefix+suffix+ext)
			_, e := os.Lstat(path)
			if e == nil {
				break
			}
			if !errors.Is(e, os.ErrNotExist) {
				return nil, trial, e
			}
			files = append(files, path)
		}
		if len(files) == len(selected) {
			return files, trial + 1, nil
		}
	}
	switch ext {
	case ".zip":
		return nil, trial, errors.New(l.tr(msgZipName))
	case ".xlsx":
		return nil, trial, errors.New(l.tr(msgXLSXName))
	}
	return nil, trial, errors.New(l.tr(msgNoName))
}

// Finish the contents before publishing a file. On Windows os.Stat(path)
// can defer looking up the file ID until os.SameFile, when MoveFileW has
// already removed the source path. File.Stat records it from the open handle.
func stageFile(src, dest string, write func(io.Writer) error) (staged, error) {
	item := staged{src: src, dest: dest}
	f, err := os.OpenFile(src, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0644)
	if err != nil {
		return item, err
	}
	sum := sha256.New()
	// Stream potentially large DXF strings in bounded chunks. Passing
	// MultiWriter.WriteString through would copy the entire string to hash it.
	buf := bufio.NewWriterSize(struct{ io.Writer }{io.MultiWriter(f, sum)}, 64<<10)
	if err = write(buf); err == nil {
		err = buf.Flush()
	}
	if err == nil {
		err = f.Sync()
	}
	if err == nil {
		item.info, err = f.Stat()
	}
	if closeErr := f.Close(); err == nil {
		err = closeErr
	}
	item.digest = sum.Sum(nil)
	return item, err
}

func (item staged) matches() (bool, error) {
	f, err := os.Open(item.dest)
	if err != nil {
		return false, err
	}
	sum := sha256.New()
	_, err = io.Copy(sum, io.LimitReader(f, item.info.Size()+1))
	if closeErr := f.Close(); err == nil {
		err = closeErr
	}
	return err == nil && bytes.Equal(sum.Sum(nil), item.digest), err
}

// A failed later sheet must not delete a replacement or an in-place edit.
// Size and timestamps alone miss equal-length edits on coarse filesystems.
func (item staged) rollback() error {
	now, err := os.Lstat(item.dest)
	if errors.Is(err, os.ErrNotExist) {
		return nil
	}
	if err != nil {
		return err
	}
	if !now.Mode().IsRegular() || now.Size() != item.info.Size() || !os.SameFile(now, item.info) {
		return nil
	}
	equal, err := item.matches()
	if err != nil || !equal {
		return err
	}
	// Recheck the directory entry after reading, before removing it.
	last, err := os.Lstat(item.dest)
	if errors.Is(err, os.ErrNotExist) {
		return nil
	}
	if err != nil {
		return err
	}
	if os.SameFile(now, last) && last.Size() == now.Size() && last.ModTime().Equal(now.ModTime()) {
		return os.Remove(item.dest)
	}
	return nil
}

// A second instance can claim the first name after Lstat. Retry only
// before publishing anything: MoveFileW consumes the staged file on success.
// Bitmap destinations following the named outputs must never be renamed.
func (l language) saveOutputs(queue []staged, dir, base, ext string, count int, selected []int) ([]string, error) {
	trial := 1
	for {
		names, next, err := l.names(dir, base, ext, count, trial, selected...)
		if err != nil {
			return nil, err
		}
		for i, path := range names {
			queue[i].dest = path
		}
		written, err := l.publishAll(queue)
		if written == 0 && errors.Is(err, os.ErrExist) {
			trial = next
			continue
		}
		if err != nil {
			return nil, err
		}
		return names, nil
	}
}

func (l language) publishAll(queue []staged) (int, error) {
	var saved []int
	for i, file := range queue {
		if e := publish(file.src, file.dest); e != nil {
			// Another conversion may have finished an identical, shared BMP
			// while this project was being staged. Never roll that file back.
			if errors.Is(e, os.ErrExist) && filepath.Ext(file.dest) == ".bmp" {
				info, err := os.Lstat(file.dest)
				if err == nil && info.Mode().IsRegular() && info.Size() == file.info.Size() {
					if equal, _ := file.matches(); equal {
						continue
					}
				}
			}
			err := fmt.Errorf(l.tr(msgSaveError), file.dest, e)
			for j := len(saved) - 1; j >= 0; j-- {
				if undoErr := queue[saved[j]].rollback(); undoErr != nil {
					err = errors.Join(err, undoErr)
				}
			}
			return len(saved), err
		}
		saved = append(saved, i)
	}
	return len(saved), nil
}

type exportMode uint8

const (
	exportDXF exportMode = iota
	exportZIP
	exportXLSX
)

func convert(path, dir string) (result, error) {
	return systemLanguage().convert(path, dir)
}
func (l language) convert(path, dir string) (result, error) {
	return l.export(path, dir, false, false)
}
func (l language) export(path, dir string, archive, libreCAD bool) (res result, err error) {
	mode := exportDXF
	if archive {
		mode = exportZIP
	}
	return l.exportEncoded(path, dir, mode, libreCAD, "auto", nil)
}

func isDrawing(ext string) bool {
	return strings.EqualFold(ext, ".spl8") || strings.EqualFold(ext, ".spl7")
}

func (l language) exportEncoded(path, dir string, mode exportMode, libreCAD bool, encoding string, selected []int) (res result, err error) {
	ext := filepath.Ext(path)
	if strings.EqualFold(ext, ".spl") {
		return res, errors.New(l.tr(msgLegacyFile))
	}
	if !isDrawing(ext) {
		return res, errors.New(l.tr(msgBadExtension))
	}
	data, err := l.load(path)
	if err != nil {
		return res, err
	}
	pages, err := l.parseWithEncoding(data, splMaxInput, splMaxSheets, splMaxDecoded, encoding)
	if err != nil {
		return res, err
	}
	// Validate the entire selection before creating the output directory.
	// A shorter project in a batch must not leave a partial selection.
	if selected == nil {
		selected = allSheetNumbers(len(pages))
	}
	for _, n := range selected {
		if n < 1 || n > len(pages) {
			return res, fmt.Errorf(l.tr(msgSheetOutside), n, len(pages))
		}
	}
	var workbook []byte
	if mode == exportXLSX {
		workbook, res.count, err = l.componentWorkbook(pages, selected)
		if err != nil {
			return result{}, err
		}
	}
	if dir == "" {
		dir = filepath.Dir(path)
	}
	if err = os.MkdirAll(dir, 0755); err != nil {
		return res, fmt.Errorf(l.tr(msgNoWrite), err)
	}
	base := strings.TrimSuffix(filepath.Base(path), filepath.Ext(path))
	if base == "" {
		base = "sPlan"
	}
	tmp, err := os.MkdirTemp(dir, ".sp8-")
	if err != nil {
		return res, fmt.Errorf(l.tr(msgNoWrite), err)
	}
	defer os.RemoveAll(tmp)
	switch mode {
	case exportZIP:
		return l.bundle(dir, tmp, base, pages, selected, libreCAD)
	case exportXLSX:
		file, e := stageFile(filepath.Join(tmp, "parts.tmp"), "", func(w io.Writer) error {
			_, err := w.Write(workbook)
			return err
		})
		if e != nil {
			return result{}, fmt.Errorf(l.tr(msgSaveError), filepath.Join(dir, base+"_parts.xlsx"), e)
		}
		res.files, err = l.saveOutputs([]staged{file}, dir, base, ".xlsx", 1, nil)
		if enc := pages[0].LegacyEncoding; enc != "" {
			res.notes = map[string]int{fmt.Sprintf(l.tr(msgXLSXEncoding), enc): 1}
		}
		return res, err
	}
	bitmaps := map[string][]byte{}
	res.notes = map[string]int{}
	var queue []staged
	for _, n := range selected {
		d := &drawing{lang: l, libreCAD: libreCAD, sheet: pages[n-1], next: 255, bitmaps: bitmaps, warnings: res.notes}
		name := filepath.Join(tmp, fmt.Sprintf("%d.tmp", n))
		file, e := stageFile(name, "", d.emit)
		if e != nil {
			return res, fmt.Errorf(l.tr(msgSheetError), n, e)
		}
		queue = append(queue, file)
		res.count += d.count
		res.texts += d.ntext
	}
	// Copy raster payloads beside the DXF. Do not overwrite names that were
	// already there. Identical images shared by several sheets are written once.
	for name, content := range bitmaps {
		target := filepath.Join(dir, name)
		// Reused images are dependencies too, even if nothing is staged.
		res.rasterPaths = append(res.rasterPaths, target)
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
		image, e := stageFile(source, target, func(w io.Writer) error {
			_, err := w.Write(content)
			return err
		})
		if e != nil {
			return res, fmt.Errorf(l.tr(msgSaveError), target, e)
		}
		queue = append(queue, image)
	}
	paths, err := l.saveOutputs(queue, dir, base, ".dxf", len(pages), selected)
	if err != nil {
		return res, err
	}
	res.files = paths
	res.bitmaps = len(bitmaps)
	return res, nil
}

// Convert a copy of the selection to zero-based indices. The same CLI
// selection is reused for every subsequent project in the batch.
func (l language) componentWorkbook(pages []Sheet, selected []int) ([]byte, int, error) {
	indices := make([]int, len(selected))
	for i, n := range selected {
		indices[i] = n - 1
	}
	lang := "en"
	if l == russian {
		lang = "ru"
	}
	b, rows, err := partsXLSX(pages, indices, lang)
	switch {
	case errors.Is(err, errPartsXLSXLimit):
		return nil, 0, errors.New(l.tr(msgXLSXLimit))
	case errors.Is(err, errPartsXLSXCell):
		return nil, 0, errors.New(l.tr(msgXLSXCell))
	case err != nil:
		return nil, 0, err
	case rows == 0:
		return nil, 0, errors.New(l.tr(msgXLSXEmpty))
	}
	return b, rows, nil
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
		name, err := absolutePath(p)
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
			if e.Type().IsRegular() && isDrawing(filepath.Ext(e.Name())) {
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

// A Windows message box has no scrollbar. Reserve more space for the
// filename or error at the end of each line than for its directory.
func compact(s string, dialog bool) string {
	limit, start, end := 600, 280, 280 // Existing console summary.
	if dialog {
		limit, start, end = 144, 48, 95
	}
	r := []rune(s)
	if len(r) > limit {
		return string(r[:start]) + "…" + string(r[len(r)-end:])
	}
	return s
}

func run(args []string) int {
	return runWithStreams(args, os.Stdout, os.Stderr)
}

// The flag package consumes the next option as a value in "-o --zip".
// Stop there so Parse reports a missing value. Literal directory names
// starting with a dash can use -o=--zip or -o ./--zip.
func optionArgs(args []string) []string {
	for i := 0; i+1 < len(args); i++ {
		arg := args[i]
		if !strings.HasPrefix(arg, "-") || arg == "-" || arg == "--" {
			break
		}
		switch arg {
		case "-o", "--o", "-lang", "--lang", "-encoding", "--encoding", "-sheets", "--sheets":
			i++
			if len(args[i]) > 1 && args[i][0] == '-' {
				return args[:i]
			}
		}
	}
	return args
}

// flag.Parse stops at the first input. Otherwise a misplaced "-o dir"
// makes dir an extra source, and a later --quiet can leave the GUI waiting.
// Reject misspellings too. Plain names such as "-layout.spl8" remain valid
// drawings. Use -- before the inputs for ambiguous file or directory names.
func misplacedOption(opts *flag.FlagSet, args []string) string {
	if i := len(args) - opts.NArg(); i > 0 && args[i-1] == "--" {
		return "" // explicit end of options, including literal "--zip" folders
	}
	for _, arg := range opts.Args() {
		if arg == "-" || !strings.HasPrefix(arg, "-") {
			continue
		}
		flagName, _, assigned := strings.Cut(arg, "=")
		if !assigned && (isDrawing(filepath.Ext(arg)) || filepath.Base(arg) != arg) {
			continue
		}
		return flagName
	}
	return ""
}

func requestsQuiet(arg string) bool {
	name, value, explicit := strings.Cut(arg, "=")
	if name != "-quiet" && name != "--quiet" {
		return false
	}
	on, _ := strconv.ParseBool(value)
	return !explicit || on
}

func runWithStreams(args []string, stdout, stderr io.Writer) int {
	l := systemLanguage()
	opts := flag.NewFlagSet("SPlan8ToDXF", flag.ContinueOnError)
	opts.SetOutput(io.Discard)
	quiet := opts.Bool("quiet", false, l.tr(msgQuiet))
	var dest string
	opts.Func("o", l.tr(msgOutputFolder), func(value string) error {
		if value == "" {
			return os.ErrInvalid
		}
		dest = value
		return nil
	})
	var sheetSpec string
	opts.Func("sheets", l.tr(msgSheetFlag), func(value string) error {
		if sheetSpec != "" || value == "" {
			return os.ErrInvalid
		}
		sheetSpec = value
		return nil
	})
	encoding := opts.String("encoding", "auto", l.tr(msgEncoding))
	libreCAD := opts.Bool("librecad", false, l.tr(msgLibreCAD))
	archive := opts.Bool("zip", false, l.tr(msgZipFlag))
	xlsx := opts.Bool("xlsx", false, l.tr(msgXLSXFlag))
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
			caption := title
			if *xlsx && !*ver {
				caption = "sPlan 7 / 8 → XLSX"
			}
			l.notify(caption, s, bad)
		}
	}
	parseErr := opts.Parse(optionArgs(args))
	var misplaced string
	if parseErr == nil {
		misplaced = misplacedOption(opts, args)
	}
	// flag stops at the first bad option. A later --quiet must still
	// prevent an unattended invocation from waiting on a message box.
	if (parseErr != nil || misplaced != "") && slices.ContainsFunc(args, requestsQuiet) {
		*quiet = true
	}
	l, valid := selectedLanguage(*requested, l)
	if !valid {
		message(l.tr(msgBadLanguage), true)
		return 2
	}
	if misplaced != "" {
		message(fmt.Sprintf(l.tr(msgOptionOrder), misplaced), true)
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
	if *encoding != "auto" && *encoding != "1251" && *encoding != "1252" {
		message(l.tr(msgBadEncoding), true)
		return 2
	}
	mode := exportDXF
	switch {
	case *xlsx && (*archive || *libreCAD):
		message(l.tr(msgXLSXConflict), true)
		return 2
	case *xlsx:
		mode = exportXLSX
	case *archive:
		mode = exportZIP
	}
	var selected []int
	if sheetSpec != "" {
		var err error
		selected, err = l.parseSheetSelection(sheetSpec)
		if err != nil {
			message(err.Error(), true)
			return 2
		}
	}
	if *ver {
		message(title+"   "+version+l.tr(msgAbout), false)
		return 0
	}
	paths := opts.Args()
	// A blank shell variable must never expand to the working directory.
	if slices.Contains(paths, "") {
		message(l.tr(msgMissingFile), true)
		return 2
	}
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
	if dest != "" {
		abs, e := absolutePath(dest)
		if e != nil {
			message(e.Error(), true)
			return 1
		}
		dest = abs
	}
	files, problems := l.expand(paths)
	// Keep message boxes short but preserve every path and error in CLI logs.
	list := func(lines []string, limit int) string {
		if *quiet {
			return strings.Join(lines, "\r\n")
		}
		shown := make([]string, min(limit, len(lines)))
		for i := range shown {
			shown[i] = compact(lines[i], runtime.GOOS == "windows")
		}
		if len(shown) < len(lines) {
			return strings.Join(shown, "\r\n") + fmt.Sprintf(l.tr(msgMore), len(lines)-len(shown))
		}
		return strings.Join(shown, "\r\n")
	}
	var created, rasters []string
	warn := map[string]int{}
	nimg, nfiles, total, labels := 0, 0, 0, 0
	for _, file := range files {
		r, e := l.exportEncoded(file, dest, mode, *libreCAD, *encoding, selected)
		if e != nil {
			label := filepath.Base(file)
			if *quiet {
				label = file
			}
			problems = append(problems, label+" — "+e.Error())
			continue
		}
		nfiles++
		created = append(created, r.files...)
		if *quiet {
			rasters = append(rasters, r.rasterPaths...)
		}
		nimg += r.bitmaps
		total += r.count
		labels += r.texts
		for why, n := range r.notes {
			warn[why] += n
		}
	}
	var parts []string
	if *xlsx && len(created) > 0 {
		parts = append(parts, fmt.Sprintf(l.tr(msgXLSXSaved), len(created), total)+list(created, 5))
	} else if *archive && len(created) > 0 {
		parts = append(parts, fmt.Sprintf(l.tr(msgZipSaved), len(created))+list(created, 5))
	} else if len(created) == 1 {
		parts = append(parts, l.tr(msgSaved)+list(created, 1))
	} else if len(created) > 1 {
		parts = append(parts, fmt.Sprintf(l.tr(msgBatchSummary), nfiles, len(created))+list(created, 5))
	}
	if len(created) > 0 && !*xlsx {
		parts = append(parts, fmt.Sprintf(l.tr(msgCounts), total, labels))
	}
	if nimg > 0 && !*archive {
		note := l.tr(msgKeepImages)
		if len(rasters) > 0 {
			// Different sheets and projects may share one bitmap on disk.
			slices.Sort(rasters)
			note += "\r\n" + strings.Join(slices.Compact(rasters), "\r\n")
		}
		parts = append(parts, note)
	}
	if len(warn) > 0 {
		var lines []string
		for why, n := range warn {
			lines = append(lines, fmt.Sprintf("%s (%d)", why, n))
		}
		sort.Strings(lines)
		if *xlsx {
			parts = append(parts, list(lines, 5))
		} else {
			parts = append(parts, l.tr(msgReview)+list(lines, 5))
		}
	}
	if len(problems) > 0 {
		parts = append(parts, l.tr(msgProblems)+list(problems, 4))
	}
	message(strings.Join(parts, "\r\n\r\n"), len(problems) > 0)
	if len(problems) > 0 {
		return 1
	}
	return 0
}

// Main runs the desktop converter and returns its exit code to the OS.
func Main() { os.Exit(run(os.Args[1:])) }
