package converter

import "syscall"

// MoveFileW without replacement protects existing drawings, even when two
// copies of the converter are started from Explorer at the same time.
func publish(tmp, dest string) error {
	src, err := syscall.UTF16PtrFromString(extendedMovePath(tmp))
	if err != nil {
		return err
	}
	dst, err := syscall.UTF16PtrFromString(extendedMovePath(dest))
	if err != nil {
		return err
	}
	return syscall.MoveFile(src, dst)
}
