//go:build !js

package converter

import (
	"archive/zip"
	"fmt"
	"io"
	"path/filepath"
	"sort"
)

// Each input gets its own archive. Use portable, generated member names
// only. Neither source files nor unrelated adjacent BMPs are ever collected.
func (l language) bundle(dir, tmp, base string, pages []Sheet, selected []int, libreCAD bool) (result, error) {
	res := result{notes: map[string]int{}}
	file, err := stageFile(filepath.Join(tmp, "archive.tmp"), "", func(w io.Writer) error {
		zw := zip.NewWriter(w)
		images := map[string][]byte{}
		digits := max(3, len(fmt.Sprint(len(pages))))
		for _, n := range selected {
			member, err := zw.Create(fmt.Sprintf("Sheet_%0*d.dxf", digits, n))
			if err != nil {
				return err
			}
			d := &drawing{lang: l, libreCAD: libreCAD, sheet: pages[n-1], next: 255, bitmaps: images, warnings: res.notes}
			if err := d.emit(member); err != nil {
				return fmt.Errorf(l.tr(msgSheetError), n, err)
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
		return result{}, fmt.Errorf(l.tr(msgSaveError), filepath.Join(dir, base+".zip"), err)
	}
	res.files, err = l.saveOutputs([]staged{file}, dir, base, ".zip", 1, nil)
	if err != nil {
		return result{}, err
	}
	return res, nil
}
