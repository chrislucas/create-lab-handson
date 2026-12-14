// Package lab define o contrato dos experimentos, o registro e o placeholder que aponta o passo do GUIA.
// É instrumento: pronto no esqueleto, não é o assunto do laboratório.
package lab

import (
	"errors"
	"fmt"
	"io"

	"handson/labkit/internal/instrument"
)

// Title aparece no cabeçalho da CLI.
const Title = "Lab Kit"

// PendingError é o placeholder do laboratório: o experimento existe, mas o código dele nasce no passo Step.
type PendingError struct{ Step int }

func (e *PendingError) Error() string {
	return fmt.Sprintf("pendente: nasce no passo %d do GUIA.md", e.Step)
}

// Pending devolve o erro que marca um experimento (ou função) ainda não implementado.
func Pending(step int) error { return &PendingError{Step: step} }

// IsPending diz se err é (ou embrulha) um PendingError.
func IsPending(err error) bool {
	var p *PendingError
	return errors.As(err, &p)
}

// Env é o que um experimento recebe: saída, argumentos e instrumentos já configurados pela CLI.
type Env struct {
	Out      io.Writer
	Args     []string
	Seed     uint64
	Rng      *instrument.Rng
	Counters *instrument.Counters // nil quando a CLI roda com --no-counters
	Tracer   *instrument.Tracer   // nil sem --trace
}

// Experiment é uma entrada da CLI (o equivalente à tela de um lab Android).
type Experiment struct {
	Name        string
	Step        int // passo do GUIA em que nasce; 0 = pronto no esqueleto
	Description string
	Run         func(env *Env) error
}

// Registry guarda os experimentos na ordem em que foram registrados.
type Registry struct{ list []Experiment }

// NewRegistry valida nomes (não vazios, únicos) e funções.
func NewRegistry(exps ...Experiment) (*Registry, error) {
	seen := map[string]bool{}
	for _, e := range exps {
		switch {
		case e.Name == "":
			return nil, errors.New("experimento sem nome")
		case seen[e.Name]:
			return nil, fmt.Errorf("experimento duplicado: %q", e.Name)
		case e.Run == nil:
			return nil, fmt.Errorf("experimento %q sem Run", e.Name)
		}
		seen[e.Name] = true
	}
	return &Registry{list: exps}, nil
}

// All devolve uma cópia da lista.
func (r *Registry) All() []Experiment { return append([]Experiment(nil), r.list...) }

// Find procura pelo nome.
func (r *Registry) Find(name string) (Experiment, bool) {
	for _, e := range r.list {
		if e.Name == name {
			return e, true
		}
	}
	return Experiment{}, false
}
