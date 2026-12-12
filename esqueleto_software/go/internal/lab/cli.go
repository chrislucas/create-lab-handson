package lab

import (
	"fmt"
	"io"
	"strconv"
	"text/tabwriter"
	"time"

	"handson/labkit/internal/instrument"
)

// Códigos de saída da CLI (iguais nos esqueletos de todas as linguagens).
const (
	ExitOK      = 0
	ExitFailed  = 1
	ExitUsage   = 2
	ExitPending = 3
)

const usage = `uso:
  lab                                   lista os experimentos
  lab <experimento> [opções] [-- args]  roda um experimento

opções:
  --seed N        semente do gerador (padrão 42): mesma semente, mesma execução
  --trace         imprime o trace do experimento
  --trace-limit N máximo de eventos guardados (padrão 1000)
  --no-counters   desliga os contadores (para medir tempo sem o custo deles)
`

// Main é a CLI inteira; cmd/lab só a chama. Fica aqui para ser testada.
func Main(args []string, out, errOut io.Writer, reg *Registry) int {
	if len(args) == 0 || args[0] == "list" {
		list(out, reg)
		return ExitOK
	}
	if args[0] == "-h" || args[0] == "--help" {
		fmt.Fprint(out, usage)
		return ExitOK
	}
	exp, ok := reg.Find(args[0])
	if !ok {
		fmt.Fprintf(errOut, "experimento desconhecido: %q\n\n", args[0])
		list(errOut, reg)
		return ExitUsage
	}
	env := &Env{Out: out, Seed: 42, Counters: instrument.NewCounters()}
	traceOn, traceLimit := false, 1000
	rest := args[1:]
	for i := 0; i < len(rest); i++ {
		switch a := rest[i]; a {
		case "--seed", "--trace-limit":
			if i+1 >= len(rest) {
				fmt.Fprintf(errOut, "%s precisa de um valor\n", a)
				return ExitUsage
			}
			n, err := strconv.ParseUint(rest[i+1], 10, 64)
			if err != nil {
				fmt.Fprintf(errOut, "%s: número inválido %q\n", a, rest[i+1])
				return ExitUsage
			}
			if a == "--seed" {
				env.Seed = n
			} else {
				traceLimit = int(n)
			}
			i++
		case "--trace":
			traceOn = true
		case "--no-counters":
			env.Counters = nil
		case "--":
			env.Args = append(env.Args, rest[i+1:]...)
			i = len(rest)
		default:
			env.Args = append(env.Args, a)
		}
	}
	env.Rng = instrument.NewRng(env.Seed)
	if traceOn {
		env.Tracer = instrument.NewTracer(traceLimit)
	}

	fmt.Fprintf(out, "▶ %s (seed=%d)\n", exp.Name, env.Seed)
	start := time.Now()
	err := exp.Run(env)
	elapsed := time.Since(start)
	if IsPending(err) {
		fmt.Fprintf(out, "⏳ %s: %v\n", exp.Name, err)
		return ExitPending
	}
	if env.Counters != nil && len(env.Counters.Names()) > 0 {
		fmt.Fprintf(out, "── contadores\n%s", env.Counters)
	}
	if env.Tracer != nil {
		fmt.Fprintf(out, "── trace (%d eventos, %d descartados)\n", len(env.Tracer.Events()), env.Tracer.Dropped())
		if _, werr := env.Tracer.WriteTo(out); werr != nil {
			return ExitFailed
		}
	}
	if err != nil {
		fmt.Fprintf(errOut, "✘ %s: %v\n", exp.Name, err)
		return ExitFailed
	}
	fmt.Fprintf(out, "✔ %s\n", elapsed.Round(time.Microsecond))
	return ExitOK
}

func list(w io.Writer, reg *Registry) {
	fmt.Fprintf(w, "%s: experimentos\n\n", Title)
	tw := tabwriter.NewWriter(w, 0, 0, 2, ' ', 0)
	for _, e := range reg.All() {
		status := "pronto"
		if e.Step > 0 {
			status = fmt.Sprintf("passo %d", e.Step)
		}
		fmt.Fprintf(tw, "  %s\t%s\t%s\n", e.Name, status, e.Description)
	}
	_ = tw.Flush()
	fmt.Fprint(w, "\n"+usage)
}
