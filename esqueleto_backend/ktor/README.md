# Esqueleto de backend: Kotlin + Ktor

Validado no lab `arquitetura/system-design/geohashing` (modo `mobile+backend`), em dez/2026: Kotlin 2.5.0, Ktor 3.6.2 (Netty), kotlinx-serialization 1.13.0, logback 1.6.8, JUnit 6.1.3, Gradle 9.9.3, toolchain 17.

```
ktor/
├── Makefile, requests.http          run (DEBUG=1) / test / lint; chamadas prontas
├── gradle/libs.versions.toml        catálogo (mesmo estilo do esqueleto Android)
└── src/main/kotlin/dev/handson/algolab/server/
    ├── Application.kt               ✅ main (HOST, PORT, CLOCK=manual, DEBUG=1) + module: /healthz, rotas, debug
    ├── AppGraph.kt                  ✅ DI manual + rotas do contrato (placeholders 501) → cresce por passo
    ├── platform/Clock.kt            ✅ Clock, SystemClock, ManualClock
    ├── platform/Problem.kt          ✅ RFC 9457: Problem, ProblemException, respondNotImplemented(passo), badRequest
    ├── platform/Http.kt             ✅ ContentNegotiation, CallId (X-Request-Id), CallLogging, StatusPages
    └── debug/DebugRoutes.kt         ✅ /debug/clock/advance (só com DEBUG=1)
src/test/.../TestSupport.kt          ✅ withServer(ManualClock), Contract.fixture(nome), putJson/postJson
src/test/.../SkeletonTest.kt         ✅ 3 testes de fumaça (healthz, 501 com o passo, relógio manual)
```

## Usar num lab

```bash
cp -R create-lab-handson/esqueleto_backend/ktor TEMA/03_projeto_pratico/backend
cd TEMA/03_projeto_pratico/backend
# troque o pacote e os nomes (macOS: sed -i ''):
grep -rl algolab . --exclude-dir=gradle | xargs sed -i '' -e 's/dev\.handson\.algolab/dev.handson.<nome>/g' -e 's/algolab-server/<nome>-server/g' -e 's/algolab\.handson\.dev/<nome>.handson.dev/g'
mv src/main/kotlin/dev/handson/algolab src/main/kotlin/dev/handson/<nome>
mv src/test/kotlin/dev/handson/algolab src/test/kotlin/dev/handson/<nome>
make test   # 3 testes de fumaça
```

- O contrato fica em `../contrato/` (o `build.gradle.kts` passa `contrato.dir` aos testes). Sem ele, só o `Contract.fixture` falha.
- Núcleo Kotlin compartilhado com o app: `includeBuild("../<nucleo>")` no `settings.gradle.kts` e `implementation("dev.handson.<nome>:<nucleo>")` (entrada sem versão no catálogo).
- Placeholder: `post("/v1/x") { call.respondNotImplemented(passo = 4) }` responde `501` com `{"passo":4}` em problem+json.
- Armadilhas: ver `GOTCHAS.md`, seção "Backend JVM (Ktor 3) e Kotlin 2.5".
