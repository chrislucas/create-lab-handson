package instrument

import (
	"fmt"
	"sort"
	"strings"
	"sync"
)

// Counters conta operações por nome (comparações, nós visitados, links atualizados…).
// Contar é determinístico; tempo não. Compare algoritmos pelos contadores e confirme com o benchmark.
type Counters struct {
	mu sync.Mutex
	m  map[string]int64
}

// NewCounters cria contadores zerados.
func NewCounters() *Counters { return &Counters{m: map[string]int64{}} }

// Inc soma 1 em name.
func (c *Counters) Inc(name string) { c.Add(name, 1) }

// Add soma n em name. Com c == nil, não faz nada.
func (c *Counters) Add(name string, n int64) {
	if c == nil {
		return
	}
	c.mu.Lock()
	c.m[name] += n
	c.mu.Unlock()
}

// Get devolve o valor de name (0 se nunca contado ou c == nil).
func (c *Counters) Get(name string) int64 {
	if c == nil {
		return 0
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.m[name]
}

// Reset zera tudo.
func (c *Counters) Reset() {
	if c == nil {
		return
	}
	c.mu.Lock()
	clear(c.m)
	c.mu.Unlock()
}

// Names devolve os nomes em ordem alfabética.
func (c *Counters) Names() []string {
	if c == nil {
		return nil
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	names := make([]string, 0, len(c.m))
	for k := range c.m {
		names = append(names, k)
	}
	sort.Strings(names)
	return names
}

// String formata uma linha por contador, alinhada.
func (c *Counters) String() string {
	names := c.Names()
	width := 0
	for _, n := range names {
		width = max(width, len(n))
	}
	var b strings.Builder
	for _, n := range names {
		fmt.Fprintf(&b, "  %-*s %d\n", width, n, c.Get(n))
	}
	return b.String()
}
