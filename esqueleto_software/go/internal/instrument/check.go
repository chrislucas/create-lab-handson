package instrument

import "testing"

// ForAll gera n casos com Rng(seed) e confere prop em cada um. Na primeira falha, diz o índice, a
// semente e o caso, para reproduzir. Uso típico: comparar o algoritmo com um oráculo de força bruta
// em entradas pequenas.
func ForAll[T any](tb testing.TB, seed uint64, n int, gen func(*Rng) T, prop func(T) error) {
	tb.Helper()
	r := NewRng(seed)
	for i := range n {
		c := gen(r)
		if err := prop(c); err != nil {
			tb.Fatalf("propriedade falhou no caso %d (seed=%d): %v\ncaso: %+v", i, seed, err, c)
			return
		}
	}
}
