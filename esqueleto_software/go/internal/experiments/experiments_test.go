package experiments

import (
	"bytes"
	"strings"
	"testing"

	"handson/labkit/internal/lab"
)

func TestRegistryRunsReadyAndPendingExperiments(t *testing.T) {
	reg := Registry()
	for _, e := range reg.All() {
		var out bytes.Buffer
		code := lab.Main([]string{e.Name, "--trace"}, &out, &out, reg)
		want := lab.ExitOK
		if e.Step > 0 {
			want = lab.ExitPending
		}
		if code != want {
			t.Errorf("%s: código %d, quer %d\n%s", e.Name, code, want, out.String())
		}
	}
	var out bytes.Buffer
	lab.Main([]string{"instrumentos", "--seed", "42"}, &out, &out, reg)
	if !strings.Contains(out.String(), "saída:   [0 1 2 3 4 5 6 7]") || !strings.Contains(out.String(), "comparisons") {
		t.Fatalf("saída:\n%s", out.String())
	}
}
