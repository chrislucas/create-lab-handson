// Package experiments registra os experimentos da CLI. No esqueleto, cada experimento do lab é um
// placeholder que aponta o passo do GUIA em que nasce; "instrumentos" mostra os instrumentos prontos.
package experiments

import (
	"fmt"

	"handson/labkit/internal/instrument"
	"handson/labkit/internal/lab"
)

// Registry monta o registro da CLI.
func Registry() *lab.Registry {
	r, err := lab.NewRegistry(
		lab.Experiment{Name: "instrumentos", Description: "demonstra contadores, trace, gerador e benchmark", Run: instruments},
		// TODO(passo 1): troque pelos experimentos do lab, cada um com lab.Pending(<passo>) até o passo dele.
		lab.Experiment{Name: "exemplo", Step: 1, Description: "placeholder do primeiro experimento", Run: func(*lab.Env) error { return lab.Pending(1) }},
	)
	if err != nil {
		panic(err)
	}
	return r
}

// instruments ordena uma permutação pequena por inserção só para exercitar os instrumentos.
func instruments(env *lab.Env) error {
	n := 8
	if len(env.Args) > 0 {
		if _, err := fmt.Sscan(env.Args[0], &n); err != nil || n < 1 {
			return fmt.Errorf("tamanho inválido %q", env.Args[0])
		}
	}
	a := make([]int, n)
	for i := range a {
		a[i] = i
	}
	env.Rng.Shuffle(n, func(i, j int) { a[i], a[j] = a[j], a[i] })
	fmt.Fprintln(env.Out, "entrada:", a)
	insertionSort(a, env.Counters, env.Tracer)
	fmt.Fprintln(env.Out, "saída:  ", a)

	input := make([]int, 1000)
	r := instrument.NewRng(env.Seed)
	stats := instrument.Measure("insertion sort n=1000", instrument.BenchOptions{}, func() []int {
		for i := range input {
			input[i] = r.IntN(1_000_000)
		}
		insertionSort(input, nil, nil)
		return input
	})
	fmt.Fprintln(env.Out, stats)
	return nil
}

func insertionSort(a []int, c *instrument.Counters, tr *instrument.Tracer) {
	for i := 1; i < len(a); i++ {
		for j := i; j > 0; j-- {
			c.Inc("comparisons")
			if a[j-1] <= a[j] {
				break
			}
			a[j-1], a[j] = a[j], a[j-1]
			c.Inc("swaps")
			if tr != nil {
				tr.Event(1, "troca %d↔%d → %v", j-1, j, a)
			}
		}
	}
}
