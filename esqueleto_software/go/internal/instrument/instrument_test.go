package instrument

import (
	"bytes"
	"errors"
	"fmt"
	"slices"
	"strings"
	"testing"
)

// Vetores do SplitMix64: os mesmos nos testes dos esqueletos Java, Kotlin e Rust.
func TestRngMatchesSplitMix64Vectors(t *testing.T) {
	r := NewRng(0)
	for _, want := range []uint64{0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F} {
		if got := r.Uint64(); got != want {
			t.Fatalf("got %#x, want %#x", got, want)
		}
	}
	r = NewRng(7)
	var draws []int
	for range 5 {
		draws = append(draws, r.IntN(100))
	}
	if !slices.Equal(draws, []int{87, 4, 46, 3, 74}) {
		t.Fatalf("IntN(100) com seed 7 = %v", draws)
	}
	a := []int{0, 1, 2, 3, 4, 5, 6, 7, 8, 9}
	NewRng(42).Shuffle(len(a), func(i, j int) { a[i], a[j] = a[j], a[i] })
	if !slices.Equal(a, []int{0, 9, 5, 8, 6, 4, 7, 2, 1, 3}) {
		t.Fatalf("Shuffle com seed 42 = %v", a)
	}
}

func TestCountersAndNilSafety(t *testing.T) {
	c := NewCounters()
	c.Inc("b")
	c.Add("a", 41)
	c.Inc("a")
	if c.Get("a") != 42 || !slices.Equal(c.Names(), []string{"a", "b"}) {
		t.Fatalf("contadores = %v", c)
	}
	if !strings.Contains(c.String(), "a 42") {
		t.Fatalf("String() = %q", c.String())
	}
	c.Reset()
	if c.Get("a") != 0 {
		t.Fatal("Reset não zerou")
	}
	var off *Counters
	off.Inc("x") // não pode entrar em pânico
	var tr *Tracer
	tr.Event(0, "nada")
	if off.Get("x") != 0 || tr.Events() != nil {
		t.Fatal("instrumento nil deveria ser no-op")
	}
}

func TestTracerIndentsAndLimits(t *testing.T) {
	tr := NewTracer(2)
	tr.Event(0, "raiz")
	tr.Event(2, "folha %d", 1)
	tr.Event(1, "descartado")
	var out bytes.Buffer
	if _, err := tr.WriteTo(&out); err != nil {
		t.Fatal(err)
	}
	if out.String() != "  raiz\n      folha 1\n" || tr.Dropped() != 1 {
		t.Fatalf("saída %q, descartados %d", out.String(), tr.Dropped())
	}
}

func TestMeasureOrdersStats(t *testing.T) {
	calls := 0
	s := Measure("soma", BenchOptions{Warmup: 2, Runs: 5}, func() int { calls++; return calls })
	if calls != 7 || s.Runs != 5 || s.Min > s.Median || s.Median > s.Max {
		t.Fatalf("calls=%d stats=%v", calls, s)
	}
}

type fakeTB struct {
	testing.TB
	msg string
}

func (f *fakeTB) Helper()                        {}
func (f *fakeTB) Fatalf(format string, a ...any) { f.msg = fmt.Sprintf(format, a...) }

func TestForAllReportsSeedAndCase(t *testing.T) {
	gen := func(r *Rng) int { return r.IntN(10) }
	ForAll(t, 1, 200, gen, func(n int) error {
		if n < 0 || n >= 10 {
			return errors.New("fora do intervalo")
		}
		return nil
	})
	f := &fakeTB{}
	ForAll(f, 3, 200, gen, func(n int) error {
		if n == 9 {
			return errors.New("achei 9")
		}
		return nil
	})
	if !strings.Contains(f.msg, "seed=3") || !strings.Contains(f.msg, "caso: 9") {
		t.Fatalf("mensagem = %q", f.msg)
	}
}

// Modelo de benchmark do testing: copie para os benchmarks do lab (go test -bench).
func BenchmarkRngUint64(b *testing.B) {
	r := NewRng(42)
	var sink uint64
	for b.Loop() {
		sink ^= r.Uint64()
	}
	_ = sink
}
