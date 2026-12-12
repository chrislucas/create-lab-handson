package instrument

import (
	"fmt"
	"runtime"
	"slices"
	"time"
)

// BenchOptions: Warmup execuções descartadas, depois Runs medidas.
type BenchOptions struct{ Warmup, Runs int }

// Stats resume as execuções medidas.
type Stats struct {
	Name                   string
	Runs                   int
	Min, Median, Mean, Max time.Duration
}

func (s Stats) String() string {
	return fmt.Sprintf("%s: mediana %v (min %v, média %v, max %v, %d execuções)",
		s.Name, s.Median, s.Min, s.Mean, s.Max, s.Runs)
}

// Measure roda fn e mede cada execução. Para comparar versões de um algoritmo na CLI; para números de
// verdade, prefira `go test -bench` (b.Loop) + benchstat. O resultado de fn é mantido vivo para o
// compilador não eliminar a chamada.
func Measure[T any](name string, opts BenchOptions, fn func() T) Stats {
	if opts.Warmup <= 0 {
		opts.Warmup = 3
	}
	if opts.Runs <= 0 {
		opts.Runs = 10
	}
	for range opts.Warmup {
		runtime.KeepAlive(fn())
	}
	d := make([]time.Duration, opts.Runs)
	var total time.Duration
	for i := range d {
		start := time.Now()
		runtime.KeepAlive(fn())
		d[i] = time.Since(start)
		total += d[i]
	}
	slices.Sort(d)
	return Stats{Name: name, Runs: opts.Runs, Min: d[0], Median: d[len(d)/2], Mean: total / time.Duration(len(d)), Max: d[len(d)-1]}
}
