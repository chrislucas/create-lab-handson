.PHONY: list run test lint bench juiz

# make run EXP=<experimento> ARGS="--seed 7 --trace"
EXP ?= instrumentos
ARGS ?=

list:
	go run ./cmd/lab

run:
	go run ./cmd/lab $(EXP) $(ARGS)

# -race: estado compartilhado sem proteção é bug, mesmo num lab de algoritmo.
test:
	go test -race -count=1 ./...

lint:
	gofmt -l . | (! grep .) && go vet ./...

# Benchmarks do testing (b.Loop). Compare versões com benchstat: go install golang.org/x/perf/cmd/benchstat@latest
bench:
	go test -run '^$$' -bench . -benchmem -count=6 ./...

# Problemas de juiz (../04_problemas.md): make juiz P=problemas/<pasta>
P ?=
juiz:
	@test -n "$(P)" || { echo "uso: make juiz P=problemas/<pasta>"; exit 2; }
	python3 problemas/juiz.py testar $(P)
