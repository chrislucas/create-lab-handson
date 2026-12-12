package instrument

// Rng é o SplitMix64: pequeno, rápido e IGUAL nos esqueletos Go, Java, Kotlin e Rust do kit.
// Mesma semente, mesma sequência em qualquer linguagem: dá para gerar um caso num lado e reproduzir no outro.
// Não é criptográfico.
type Rng struct{ state uint64 }

// NewRng cria o gerador com a semente dada.
func NewRng(seed uint64) *Rng { return &Rng{state: seed} }

// Uint64 devolve o próximo número.
func (r *Rng) Uint64() uint64 {
	r.state += 0x9E3779B97F4A7C15
	z := r.state
	z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9
	z = (z ^ (z >> 27)) * 0x94D049BB133111EB
	return z ^ (z >> 31)
}

// IntN devolve um inteiro em [0, n). Usa resto (viés desprezível para n pequeno; é o mesmo em todas as linguagens).
func (r *Rng) IntN(n int) int {
	if n <= 0 {
		panic("IntN: n deve ser > 0")
	}
	return int(r.Uint64() % uint64(n))
}

// Float64 devolve um número em [0, 1).
func (r *Rng) Float64() float64 { return float64(r.Uint64()>>11) * 0x1.0p-53 }

// Shuffle embaralha n elementos (Fisher–Yates, de trás para a frente).
func (r *Rng) Shuffle(n int, swap func(i, j int)) {
	for i := n - 1; i > 0; i-- {
		swap(i, r.IntN(i+1))
	}
}
