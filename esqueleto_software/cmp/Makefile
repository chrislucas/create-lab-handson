.PHONY: list run test test-all lint bench juiz install desktop web android ios prints prints-verificar

# make run EXP=<experimento> ARGS="--seed 7 --trace"
EXP ?= instrumentos
ARGS ?=

list:
	./gradlew -q :cli:run

run:
	./gradlew -q :cli:run --args="$(EXP) $(ARGS)"

# Os apps: a mesma tela (:shared) em cada plataforma.
desktop:
	./gradlew :desktopApp:run

# Servidor de desenvolvimento em http://localhost:8080 (navegador com WasmGC).
web:
	./gradlew :webApp:wasmJsBrowserDevelopmentRun

# Emulador ligado ou aparelho conectado.
android:
	./gradlew :androidApp:installDebug

# No Xcode: rode o alvo iosApp num simulador (o build chama :shared:embedAndSignAppleFrameworkForXcode).
ios:
	open iosApp/iosApp.xcodeproj

# Rápido (JVM): núcleo + ViewModel + teste de UI no Desktop.
test:
	./gradlew :core:jvmTest :shared:jvmTest

# Prints das telas (Roborazzi, no Desktop): grava as referências / falha se alguma tela mudou.
# O make test roda os testes de print sem gravar nem comparar.
prints:
	./gradlew :shared:recordRoborazziJvm

prints-verificar:
	./gradlew :shared:verifyRoborazziJvm

# Todos os alvos: JVM, Android (host), iOS (simulador; só no macOS) e Wasm (Node no :core, Chrome no :shared).
test-all:
	./gradlew allTests :core:testAndroidHostTest :shared:testAndroidHostTest

# allWarningsAsErrors já roda na compilação; test-all compila todos os alvos.
lint:
	./gradlew :core:compileTestKotlinJvm :shared:compileTestKotlinJvm :cli:compileKotlin :desktopApp:compileKotlin

install:
	./gradlew -q :cli:installDist && echo "rode: cli/build/install/lab/bin/lab"

bench: install
	cli/build/install/lab/bin/lab $(EXP) $(ARGS)

# Problemas de juiz (../04_problemas.md): make juiz P=problemas/<pasta>
P ?=
juiz:
	@test -n "$(P)" || { echo "uso: make juiz P=problemas/<pasta>"; exit 2; }
	python3 problemas/juiz.py testar $(P)
