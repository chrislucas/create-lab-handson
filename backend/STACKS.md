# Stacks de backend: como identificar e como montar

> Lido pelo [`PROMPT_BACKEND.md`](../PROMPT_BACKEND.md) (§2 e fases 3–4). A arquitetura (camadas, contrato, testes) é a de [`ARQUITETURA_BACKEND.md`](ARQUITETURA_BACKEND.md); aqui está só a tradução para cada linguagem.
> **Versões:** use sempre a estável mais recente, conferida na página oficial de releases no dia, e anote no `ARQUITETURA.md` do projeto. A coluna "validado no kit" diz o que já compilou nesta máquina.

---

## 1. Como identificar a linguagem e o framework

Pare na **primeira** evidência que decidir. Registre qual foi.

| # | Evidência | Como olhar |
|---|---|---|
| 1 | `AJUSTES` (`backend em …`) | linha do usuário |
| 2 | **Código nas `FONTES`** | arquivos de build e extensões (tabela abaixo); imports dos arquivos soltos |
| 3 | **Texto das fontes** | título ("App Authenticator Android e **Go**"), linguagem dos trechos de código, bibliotecas citadas (`pquerna/otp` → Go; `io.ktor` → Ktor; `FastAPI` → Python) |
| 4 | Projetos vizinhos | pastas irmãs de `TEMA` e o restante do repositório (o usuário costuma repetir a stack) |
| 5 | Padrão do kit | modo `mobile+backend` → **Kotlin + Ktor** (mesma linguagem do app; o contrato e o domínio podem ser lidos pelos dois lados). Modo `backend` → **Go** (biblioteca padrão), que tem esqueleto pronto. Diga no plano que foi o padrão |

| Arquivo / sinal | Linguagem | Framework provável |
|---|---|---|
| `go.mod`, `*.go`; `net/http`, `chi`, `gin`, `echo` | Go | biblioteca padrão (`net/http`, Go 1.22+ tem método e curinga no roteador) ou o roteador importado |
| `build.gradle(.kts)` com `io.ktor` / `application` | Kotlin | Ktor |
| `build.gradle(.kts)`/`pom.xml` com `spring-boot` | Kotlin ou Java | Spring Boot |
| `package.json` com `fastify` / `express` / `@nestjs` / `hono` | TypeScript/JavaScript | o citado (prefira TypeScript) |
| `pyproject.toml` / `requirements.txt` com `fastapi` / `django` / `flask` | Python | o citado |
| `Cargo.toml` (`axum`, `actix-web`) | Rust | o citado |
| `*.csproj` (`Microsoft.AspNetCore`) | C# | ASP.NET Core (minimal APIs) |
| `*.proto` | qualquer | gRPC: a linguagem vem das outras evidências |

**Framework:** se as fontes usam só a biblioteca padrão, mantenha a biblioteca padrão (não acrescente framework sem motivo do tema). Se usam um framework, use-o, na versão atual. Bibliotecas de domínio citadas pelas fontes (ex.: `pquerna/otp`) entram como **comparação**: o lab costuma implementar o mecanismo à mão primeiro (é o assunto) e comparar com a biblioteca num passo seguinte, como as fontes do TOTP já fazem (`totp_server_without_library.go`).

---

## 2. Go (esqueleto pronto)

| Item | Escolha |
|---|---|
| Validado no kit | Go 1.25.6 (`esqueleto_backend/go`: `gofmt`, `go vet`, `go test -race`, `curl` 🔬) |
| Criar | `KIT/scripts/novo_backend.sh <destino> go <nome>` |
| Roteador | `net/http` (`mux.HandleFunc("POST /v1/x/{id}", h)`, `r.PathValue("id")`) |
| JSON | `encoding/json`; DTOs com tags; `json.Decoder` + `DisallowUnknownFields` na borda quando o contrato for estrito |
| Log | `log/slog` (JSON) |
| Config | variáveis de ambiente (`ADDR`, `DEBUG`) lidas no `main` |
| Testes | `testing` + `net/http/httptest`; tabelas de casos; `go test -race -count=1 ./...` |
| Lint | `gofmt -l .` vazio + `go vet ./...` (`staticcheck` se instalado) |
| Banco (se o tema pedir) | `pgx` + migrações (`goose` ou `golang-migrate`); `testcontainers-go` |
| Cripto | `crypto/hmac`, `crypto/sha1|sha256`, `crypto/subtle.ConstantTimeCompare`, `crypto/rand`, `encoding/base32` |
| Rodar | `make run` (`DEBUG=1 go run ./cmd/server`) |

Estrutura (o esqueleto já tem o que está marcado ✅):

```
backend/
├── go.mod                                  ✅ módulo handson/<nome>
├── Makefile                                ✅ run, test (-race), lint
├── requests.http                           ✅ chamadas prontas (VS Code REST Client / IntelliJ HTTP Client)
├── api/openapi.yaml                        ✅ (no modo mobile+backend, o contrato vai para ../contrato/)
├── cmd/server/main.go                      ✅ config, DI manual, graceful shutdown
└── internal/
    ├── platform/clock/                     ✅ Clock, System, Manual (+ teste com -race)
    ├── platform/httpx/                     ✅ Problem (RFC 9457), NotImplemented(passo), RequestID, Logging, Recover
    ├── app/routes.go                       ✅ rotas; placeholders 501 → você troca por passo
    └── <feature>/{domain,app,transport,adapter}/   passos do GUIA
```

Placeholder: `mux.HandleFunc("POST /v1/totp/verify", httpx.NotImplemented(4)) // TODO(passo 4)`.

## 3. Kotlin + Ktor

| Item | Escolha |
|---|---|
| Validado no kit | [`esqueleto_backend/ktor/`](../esqueleto_backend/ktor/README.md) (Ktor 3.6.2, Kotlin 2.5, JUnit 6; validado no lab `arquitetura/system-design/geohashing`): copie e renomeie o pacote como o README dele mostra |
| Criar | projeto Gradle (Kotlin JVM, toolchain 17 ou 21) com o plugin `io.ktor.plugin`; mesmo estilo de version catalog do esqueleto Android |
| Servidor | Ktor server (engine Netty ou CIO), `ContentNegotiation` + `kotlinx.serialization`, `StatusPages` para mapear erros para RFC 9457, `CallId` + `CallLogging` |
| Testes | `testApplication { }` (ktor-server-test-host), JUnit 5 ou kotest, `kotlinx-coroutines-test` |
| Lint | ktlint ou detekt |
| Banco | Exposed ou jOOQ + Flyway; Testcontainers |
| Pastas | `src/main/kotlin/dev/handson/<nome>/{Application.kt, platform/, <feature>/{domain,app,transport,adapter}}` |
| Placeholder | `post("/v1/x") { call.respondProblem(HttpStatusCode.NotImplemented, passo = 4) }` |
| Rodar | `./gradlew run` |

No modo `mobile+backend`, os DTOs podem morar num módulo Kotlin compartilhado só se o tema for esse (KMP); o padrão é cada lado com os seus, validados pelas mesmas fixtures do contrato.

## 4. Spring Boot (Kotlin)

| Item | Escolha |
|---|---|
| Criar | start.spring.io (Gradle Kotlin DSL, Kotlin, Web, Validation, Actuator) |
| Erros | `ProblemDetail` (RFC 9457 nativo) + `@RestControllerAdvice` |
| Testes | `@WebMvcTest` + `MockMvc` para a borda; `@SpringBootTest` só para integração |
| DI | a do Spring (é a stack; diga isso no `ARQUITETURA.md`) |
| Placeholder | controller que lança `ResponseStatusException(NOT_IMPLEMENTED)` com `passo` no `ProblemDetail` |

## 5. TypeScript (Node)

| Item | Escolha |
|---|---|
| Criar | `npm init`, TypeScript estrito, Fastify (ou o framework das fontes), `zod` para validar a borda |
| Testes | `vitest` + `fastify.inject` (ou `supertest`) |
| Lint | `eslint` + `prettier` (ou `biome`) |
| Pastas | `src/{server.ts, platform/, <feature>/{domain,app,transport,adapter}}` |
| Placeholder | `app.post('/v1/x', (_, reply) => reply.code(501).type('application/problem+json').send({ title: 'Not Implemented', status: 501, passo: 4 }))` |

## 6. Python

| Item | Escolha |
|---|---|
| Criar | `uv` (ou `venv` + `pip`), Python 3.12+, FastAPI + Pydantic (ou o framework das fontes) |
| Testes | `pytest` + `fastapi.testclient.TestClient` / `httpx` |
| Lint | `ruff` (lint + format), `mypy` se o tema for tipagem |
| Pastas | `app/{main.py, platform/, <feature>/{domain,app,transport,adapter}}` |
| Placeholder | rota que devolve `JSONResponse(status_code=501, media_type="application/problem+json", content={..., "passo": 4})` |
| Atenção | o Python do sistema desta máquina é 3.9 (ver `AMBIENTE_LOCAL.md`): use `uv` para fixar a versão |

## 7. Outras stacks

Mesmo mapa: entrada (`main`), `platform/` (config, log, relógio, erros, middleware), features com `domain/app/transport/adapter`, testes de borda com servidor em memória, formatador + linter padrão da linguagem, placeholder 501 com `passo`. Escreva no plano como cada item foi traduzido.

## 8. Lado Android num lab `mobile+backend`

- Criado com `KIT/scripts/novo_projeto.sh TEMA/03_projeto_pratico/android …` e o padrão de [`../ARQUITETURA.md`](../ARQUITETURA.md).
- Rede: OkHttp 5 / Retrofit 3 (já opcionais no catálogo do esqueleto), `mockwebserver3` nos testes, com as fixtures do contrato copiadas para `app/src/test/resources/contrato/` (ou lidas de `../contrato/` por caminho relativo no teste).
- URL base por `BuildConfig` (debug: `http://10.0.2.2:8080/`), `network_security_config` permitindo HTTP **só** para `10.0.2.2`/`localhost` no source set `debug`.
- Para comandos de validação ponta a ponta, ver `GOTCHAS.md` (mobile + backend).
