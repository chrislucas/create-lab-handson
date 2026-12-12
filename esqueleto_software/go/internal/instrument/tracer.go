package instrument

import (
	"fmt"
	"io"
	"strings"
)

// Tracer guarda eventos do algoritmo (um por linha, indentados pela profundidade da recursão) até um
// limite; o resto é contado em Dropped. Use para ver o algoritmo andar em entradas pequenas.
type Tracer struct {
	limit   int
	events  []string
	dropped int
}

// NewTracer cria um tracer que guarda até limit eventos (limit <= 0 vira 1000).
func NewTracer(limit int) *Tracer {
	if limit <= 0 {
		limit = 1000
	}
	return &Tracer{limit: limit}
}

// Event registra um evento na profundidade depth. Com t == nil, não faz nada; num laço quente,
// teste t != nil antes, para não pagar a montagem dos argumentos.
func (t *Tracer) Event(depth int, format string, args ...any) {
	if t == nil {
		return
	}
	if len(t.events) >= t.limit {
		t.dropped++
		return
	}
	t.events = append(t.events, strings.Repeat("  ", depth)+fmt.Sprintf(format, args...))
}

// Events devolve os eventos guardados.
func (t *Tracer) Events() []string {
	if t == nil {
		return nil
	}
	return t.events
}

// Dropped diz quantos eventos passaram do limite.
func (t *Tracer) Dropped() int {
	if t == nil {
		return 0
	}
	return t.dropped
}

// WriteTo escreve um evento por linha.
func (t *Tracer) WriteTo(w io.Writer) (int64, error) {
	var total int64
	for _, e := range t.Events() {
		n, err := fmt.Fprintln(w, "  "+e)
		total += int64(n)
		if err != nil {
			return total, err
		}
	}
	return total, nil
}
