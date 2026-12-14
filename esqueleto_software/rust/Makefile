.PHONY: list run test lint bench juiz

# make run EXP=<experimento> ARGS="--seed 7 --trace"
EXP ?= instrumentos
ARGS ?=

list:
	cargo run -q

run:
	cargo run -q -- $(EXP) $(ARGS)

test:
	cargo test -q

lint:
	cargo fmt --check && cargo clippy -q --all-targets -- -D warnings

# Medição sempre em release: debug do Rust é 10-50x mais lento e muda a comparação.
bench:
	cargo run -q --release -- $(EXP) $(ARGS)

# Problemas de juiz (../04_problemas.md): make juiz P=problemas/<pasta>
P ?=
juiz:
	@test -n "$(P)" || { echo "uso: make juiz P=problemas/<pasta>"; exit 2; }
	python3 problemas/juiz.py testar $(P)
