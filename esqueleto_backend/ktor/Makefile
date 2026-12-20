.PHONY: run test lint

# DEBUG=1 liga as rotas /debug/*; PORT muda a porta (padrão 8080); HOST, o endereço (padrão 127.0.0.1, que o emulador alcança por 10.0.2.2). CLOCK=manual congela o relógio.
run:
	DEBUG=1 ./gradlew run

test:
	./gradlew test

# Sem linter extra no lab: o compilador já roda com allWarningsAsErrors.
lint:
	./gradlew compileKotlin compileTestKotlin
