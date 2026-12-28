package main

import (
	"archive/zip"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"sort"
)

// Each input gets its own archive. Use portable, generated member names
// only. Neither source files nor unrelated adjacent BMPs are ever collected.
func (l language) bundle(dir, tmp, base string, pages []Sheet, libreCAD bool) (result, error) {
	res := result{notes: map[string]int{}}
	var dest string
	for trial := 1; trial < 10000; trial++ {
		// The .zip and .dxf suffixes have the same byte length.
		path := filepath.Join(dir, outputPrefix(base, trial, 1)+".zip")
		if _, err := os.Lstat(path); errors.Is(err, os.ErrNotExist) {
			dest = path
			break
		} else if err != nil {
			return result{}, err
		}
	}
	if dest == "" {
		return result{}, errors.New(l.tr(msgZipName))
	}
	file, err := stageFile(filepath.Join(tmp, "archive.tmp"), dest, func(w io.Writer) error {
		zw := zip.NewWriter(w)
		images := map[string][]byte{}
		digits := max(3, len(fmt.Sprint(len(pages))))
		for i, sheet := range pages {
			member, err := zw.Create(fmt.Sprintf("Sheet_%0*d.dxf", digits, i+1))
			if err != nil {
				return err
			}
			d := &drawing{lang: l, libreCAD: libreCAD, sheet: sheet, next: 255, bitmaps: images, warnings: res.notes}
			if err := d.emit(member); err != nil {
				return fmt.Errorf(l.tr(msgSheetError), i+1, err)
			}
			res.count += d.count
			res.texts += d.ntext
		}
		names := make([]string, 0, len(images))
		for name := range images {
			names = append(names, name)
		}
		sort.Strings(names)
		for _, name := range names {
			member, err := zw.Create(name)
			if err != nil {
				return err
			}
			if _, err = member.Write(images[name]); err != nil {
				return err
			}
		}
		res.bitmaps = len(images)
		return zw.Close()
	})
	if err != nil {
		return result{}, fmt.Errorf(l.tr(msgSaveError), dest, err)
	}
	if err = l.publishAll([]staged{file}); err != nil {
		return result{}, err
	}
	res.files = []string{dest}
	return res, nil
}
