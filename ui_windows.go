package main

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"syscall"
	"unicode/utf16"
	"unsafe"
)

// OPENFILENAMEW из commdlg.h. На Win64 размер структуры 152 байта,
// lpstrFile и Flags расположены по смещениям 48 и 96 соответственно.
type openFileNameW struct {
	size                   uint32
	owner, instance        uintptr
	filter, customFilter   *uint16
	maxCustom, filterIndex uint32
	file                   *uint16
	maxFile                uint32
	fileTitle              *uint16
	maxFileTitle           uint32
	initialDir, title      *uint16
	flags                  uint32
	fileOffset, extension  uint16
	defaultExt             *uint16
	customData, hook       uintptr
	templateName           *uint16
	reserved               uintptr
	reservedFlags, flagsEx uint32
}

// Use the user interface language, not the keyboard layout or regional settings.
func systemLanguage() language {
	get := syscall.NewLazyDLL("kernel32.dll").NewProc("GetUserDefaultUILanguage")
	if err := get.Find(); err != nil {
		return english
	}
	id, _, _ := get.Call()
	return windowsLanguage(uint16(id))
}

// Load dialog libraries from the system folder, independent of the drawing directory.
func (l language) dialogDLL(name string) (*syscall.DLL, error) {
	getDir := syscall.NewLazyDLL("kernel32.dll").NewProc("GetSystemDirectoryW")
	buf := make([]uint16, 32768)
	n, _, err := getDir.Call(uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
	if n == 0 || n >= uintptr(len(buf)) {
		return nil, fmt.Errorf(l.tr(msgSystemFolder), err)
	}
	return syscall.LoadDLL(filepath.Join(syscall.UTF16ToString(buf[:n]), name))
}

func (l language) pickFiles() ([]string, error) {
	const (
		ofnHideReadOnly     = 0x00000004
		ofnNoChangeDir      = 0x00000008
		ofnAllowMultiSelect = 0x00000200
		ofnPathMustExist    = 0x00000800
		ofnFileMustExist    = 0x00001000
		ofnExplorer         = 0x00080000
		ofnDontAddToRecent  = 0x02000000
		fnerrBufferTooSmall = 0x3003
	)
	dll, err := l.dialogDLL("comdlg32.dll")
	if err != nil {
		return nil, err
	}
	defer dll.Release()
	open, err := dll.FindProc("GetOpenFileNameW")
	if err != nil {
		return nil, err
	}
	extendedError, err := dll.FindProc("CommDlgExtendedError")
	if err != nil {
		return nil, err
	}

	// Строки фильтра разделены нулями. В конце нужны два нуля.
	filter := utf16.Encode([]rune(l.tr(msgFilter)))
	title, _ := syscall.UTF16PtrFromString(l.tr(msgPicker))
	names := make([]uint16, 65535)
	ofn := openFileNameW{
		size:        uint32(unsafe.Sizeof(openFileNameW{})),
		filter:      &filter[0],
		filterIndex: 1,
		file:        &names[0],
		maxFile:     uint32(len(names)), // число элементов UTF-16, не байтов
		title:       title,
		flags: ofnHideReadOnly | ofnNoChangeDir | ofnExplorer | ofnAllowMultiSelect |
			ofnPathMustExist | ofnFileMustExist | ofnDontAddToRecent,
	}

	// GetOpenFileNameW может проигнорировать OFN_NOCHANGEDIR. Диалог запускается
	// до обработки файлов, когда других операций с рабочей папкой ещё нет.
	cwd, err := os.Getwd()
	if err != nil {
		return nil, err
	}
	// Расширенный код ошибки нужно получить на том же потоке, что и диалог.
	runtime.LockOSThread()
	ok, _, _ := open.Call(uintptr(unsafe.Pointer(&ofn)))
	var code uintptr
	if ok == 0 {
		code, _, _ = extendedError.Call()
	}
	runtime.UnlockOSThread()
	runtime.KeepAlive(&ofn)
	if current, e := os.Getwd(); e != nil || current != cwd {
		if e := os.Chdir(cwd); e != nil {
			return nil, fmt.Errorf(l.tr(msgRestoreFolder), e)
		}
	}
	if ok == 0 {
		switch code {
		case 0:
			return nil, nil // Отмена или закрытие окна.
		case fnerrBufferTooSmall:
			return nil, fmt.Errorf("%s", l.tr(msgManyFiles))
		default:
			return nil, fmt.Errorf(l.tr(msgDialogError), code)
		}
	}

	// Один путь или каталог и несколько имён. Пробелы входят в имена.
	var paths []string
	for len(names) > 0 {
		end := slices.Index(names, uint16(0))
		if end <= 0 {
			break
		}
		paths = append(paths, syscall.UTF16ToString(names[:end]))
		names = names[end+1:]
	}
	if len(paths) > 1 {
		dir := paths[0]
		paths = paths[1:]
		for i, name := range paths {
			paths[i] = filepath.Join(dir, name)
		}
	}
	return paths, nil
}

func (l language) notify(title, body string, failed bool) {
	const (
		mbIconError       = 0x10
		mbIconInformation = 0x40
		mbSetForeground   = 0x10000
	)
	dll, err := l.dialogDLL("user32.dll")
	if err != nil {
		return
	}
	defer dll.Release()
	messageBox, err := dll.FindProc("MessageBoxW")
	if err != nil {
		return
	}
	icon := uintptr(mbIconInformation)
	if failed {
		icon = mbIconError
	}
	caption, _ := syscall.UTF16PtrFromString(strings.ReplaceAll(title, "\x00", "�"))
	text, _ := syscall.UTF16PtrFromString(strings.ReplaceAll(body, "\x00", "�"))
	messageBox.Call(0, uintptr(unsafe.Pointer(text)), uintptr(unsafe.Pointer(caption)), icon|mbSetForeground)
}
