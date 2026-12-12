.PHONY: list run test test-all lint bench juiz install

# make run EXP=<experimento> ARGS="--seed 7 --trace"
EXP ?= instrumentos
ARGS ?=

list:
	./gradlew -q :cli:run

run:
	./gradlew -q :cli:run --args="$(EXP) $(ARGS)"

# Rápido (JVM): o ciclo de cada passo.
test:
	./gradlew :core:jvmTest

# Os MESMOS testes em todos os alvos: JVM, Android (host), iOS (simulador; só no macOS) e Wasm (Node).
test-all:
	./gradlew :core:allTests :core:testAndroidHostTest

# allWarningsAsErrors já roda na compilação; test-all compila todos os alvos.
lint:
	./gradlew :core:compileTestKotlinJvm :cli:compileKotlin

# Binário fora do Gradle (códigos de saída reais, sem o tempo de configuração do Gradle).
install:
	./gradlew -q :cli:installDist && echo "rode: cli/build/install/lab/bin/lab"

# Benchmark da CLI na JVM (Bench.measure). Para números publicáveis, use kotlinx-benchmark (Ajustes).
bench: install
	cli/build/install/lab/bin/lab $(EXP) $(ARGS)

# Problemas de juiz (../04_problemas.md): make juiz P=problemas/<pasta>
P ?=
juiz:
	@test -n "$(P)" || { echo "uso: make juiz P=problemas/<pasta>"; exit 2; }
	python3 problemas/juiz.py testar $(P)
