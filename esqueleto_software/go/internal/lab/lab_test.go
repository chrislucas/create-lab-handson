package lab

import (
	"bytes"
	"errors"
	"fmt"
	"strings"
	"testing"
)

func registry(t *testing.T) *Registry {
	t.Helper()
	r, err := NewRegistry(
		Experiment{Name: "ok", Description: "conta", Run: func(env *Env) error {
			env.Counters.Add("draws", 3)
			env.Tracer.Event(0, "draw %d", env.Rng.IntN(100))
			fmt.Fprintln(env.Out, "args:", env.Args)
			return nil
		}},
		Experiment{Name: "todo", Step: 4, Description: "placeholder", Run: func(*Env) error { return Pending(4) }},
	)
	if err != nil {
		t.Fatal(err)
	}
	return r
}

func TestPendingNamesTheStep(t *testing.T) {
	err := fmt.Errorf("embrulhado: %w", Pending(7))
	if !IsPending(err) || !strings.Contains(err.Error(), "passo 7") {
		t.Fatalf("err = %v", err)
	}
	if IsPending(errors.New("outro")) {
		t.Fatal("erro comum tratado como pendente")
	}
}

func TestRegistryRejectsDuplicates(t *testing.T) {
	run := func(*Env) error { return nil }
	if _, err := NewRegistry(Experiment{Name: "a", Run: run}, Experiment{Name: "a", Run: run}); err == nil {
		t.Fatal("aceitou nome duplicado")
	}
}

func TestCLI(t *testing.T) {
	reg := registry(t)
	cases := []struct {
		args []string
		code int
		want string
	}{
		{nil, ExitOK, "todo  passo 4"},
		{[]string{"ok", "--seed", "7", "--trace", "x"}, ExitOK, "draw 87"}, // SplitMix64(7).IntN(100) = 87
		{[]string{"ok", "--", "--seed"}, ExitOK, "args: [--seed]"},
		{[]string{"todo"}, ExitPending, "nasce no passo 4"},
		{[]string{"nada"}, ExitUsage, "desconhecido"},
		{[]string{"ok", "--seed"}, ExitUsage, "precisa de um valor"},
	}
	for _, c := range cases {
		var out bytes.Buffer
		code := Main(c.args, &out, &out, reg)
		if code != c.code || !strings.Contains(out.String(), c.want) {
			t.Errorf("lab %v: código %d (quer %d), saída:\n%s\nquer conter %q", c.args, code, c.code, out.String(), c.want)
		}
	}
}
