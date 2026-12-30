//go:build !windows && !js

package converter

import (
	"fmt"
	"os"
)

func systemLanguage() language { return envLanguage(os.Getenv) }

func (l language) pickFiles() ([]string, error) {
	return nil, fmt.Errorf("%s", l.tr(msgChoosePath))
}
func (l language) notify(title, body string, failed bool) {
	f := os.Stdout
	if failed {
		f = os.Stderr
	}
	fmt.Fprintln(f, title+"\n"+body)
}

// link(2) publishes a fully written file only if the destination is unused.
func publish(tmp, dest string) error { return os.Link(tmp, dest) }
