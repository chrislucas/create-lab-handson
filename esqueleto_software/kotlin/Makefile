.PHONY: list run test lint bench juiz install

# make run EXP=<experimento> ARGS="--seed 7 --trace"
EXP ?= instrumentos
ARGS ?=

list:
	./gradlew -q run

run:
	./gradlew -q run --args="$(EXP) $(ARGS)"

test:
	./gradlew test

# allWarningsAsErrors já roda na compilação.
lint:
	./gradlew compileKotlin compileTestKotlin

# Binário fora do Gradle (códigos de saída reais, sem o tempo de configuração do Gradle).
install:
	./gradlew -q installDist && echo "rode: build/install/lab/bin/lab"

# Benchmark da CLI (Bench.measure). Para números publicáveis, use JMH (Ajustes: JMH).
bench: install
	build/install/lab/bin/lab $(EXP) $(ARGS)

# Problemas de juiz (../04_problemas.md): make juiz P=problemas/<pasta>
P ?=
juiz:
	@test -n "$(P)" || { echo "uso: make juiz P=problemas/<pasta>"; exit 2; }
	python3 problemas/juiz.py testar $(P)
