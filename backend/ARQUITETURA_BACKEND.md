# ARQUITETURA PADRÃO do lado servidor (labs de backend e de mobile + backend)

> Vale para qualquer linguagem. A tradução para cada stack (pastas, bibliotecas, comandos) está em [`STACKS.md`](STACKS.md).
> O lado Android de um lab `mobile+backend` segue [`../ARQUITETURA.md`](../ARQUITETURA.md) sem mudanças.
> O `ARQUITETURA.md` de cada projeto explica só as escolhas **daquele** projeto ([modelo](../modelos/ARQUITETURA_projeto_backend.md)).

---

## 1. Princípios

São os mesmos do Android, traduzidos:

1. **Feature primeiro.** Pastas por capacidade de negócio (`totp/`, `payments/`), não por tipo técnico (`controllers/`, `services/`).
2. **Regra de dependência:** `transport → app → domain ← adapters`. O domínio não importa framework, banco nem HTTP. Portas (interfaces) ficam do lado de quem **usa**; adaptadores implementam.
3. **Crie a camada quando houver algo para pôr nela.** Um handler que chama uma função pura não precisa de "service" no meio.
4. **Comece com memória, troque por infraestrutura quando o assunto pedir.** Repositório em memória atrás de uma interface; Postgres/Redis só se o tema for persistência, concorrência entre instâncias ou se `AJUSTES` pedir.
5. **Um binário, um processo**, até haver motivo (§10).

## 2. Camadas

| Camada | Responsabilidade | Não pode |
|---|---|---|
| `transport` (HTTP/gRPC) | decodificar, validar a forma, autenticar, chamar `app`, mapear resultado e erro para status + corpo | ter regra de negócio |
| `app` (casos de uso) | orquestrar: carregar, aplicar regra do domínio, persistir, emitir eventos; definir transação | conhecer HTTP |
| `domain` | regras puras, tipos, erros de negócio; funções determinísticas (relógio e aleatoriedade entram por parâmetro) | fazer I/O |
| `adapters` | implementações das portas: repositório (memória, SQL), clientes externos, criptografia, fila | decidir regra |
| `platform` | configuração, logger, relógio, middleware (request ID, recover, timeout, caos), servidor | conhecer features |

**Equivalência com o Android:** `transport` ≈ `presentation` (a borda), `app` ≈ ViewModel + use case (orquestração), `domain` = `domain`, `adapters` ≈ `data`. Por isso um mecanismo do tema costuma ter "dono" claro nos dois lados.

## 3. Pastas (genérico)

```
<backend>/
├── cmd/server/ (ou Main/Application)  ponto de entrada: lê config, monta dependências à mão, sobe o servidor
├── internal/ (ou src/main/…)
│   ├── platform/                      config, log, clock, httpx (erros, middleware), server
│   └── <feature>/
│       ├── domain/                    tipos, regras puras, erros
│       ├── app/                       casos de uso (só se orquestram algo)
│       ├── transport/                 handlers/rotas + DTOs da borda
│       └── adapter/                   store (memory/sql), clientes externos
├── api/openapi.yaml                   (ou ../contrato/ no modo mobile+backend)
├── requests.http · scripts/           chamadas prontas
└── testes ao lado do código (Go, Node) ou em src/test (JVM), pela convenção da stack
```

**DI:** manual, no ponto de entrada (`main` monta o grafo). Framework de DI só se a stack o impõe (Spring) ou se o tema for DI.

## 4. Contrato

- **Fonte da verdade:** `openapi.yaml` (REST) ou `.proto` (gRPC), com **exemplos** de requisição e resposta. Os exemplos são as fixtures dos testes dos dois lados.
- **Versionamento:** prefixo `/v1`. Mudança incompatível = nova versão ou campo novo opcional; nunca mude o significado de um campo existente (apps antigos continuam em produção por meses).
- **Erros:** RFC 9457 (`application/problem+json`: `type`, `title`, `status`, `detail`, + campos próprios). O app decide pelo `type`/`status`, nunca pelo texto.
- **Idempotência:** operações que o app pode repetir (retry após timeout) aceitam `Idempotency-Key` ou são idempotentes por natureza.
- **Tempo:** instantes em UTC (RFC 3339 ou epoch em segundos, decidido no contrato); o servidor é a referência de tempo quando o tema depende de relógio.

## 5. Erros, validação e cancelamento

- Erros de domínio são **tipos/valores** (Go: `errors.Is/As` com sentinelas; Kotlin: `sealed interface`), mapeados para HTTP num só lugar do `transport`.
- Validação de forma na borda; validação de regra no domínio.
- Toda operação de I/O tem timeout e respeita cancelamento (Go: `context.Context` do `*http.Request`; Kotlin: corrotinas). O servidor tem `ReadHeaderTimeout`/limites de corpo.
- Nunca vaze detalhes internos (stack trace, SQL) no corpo de erro.

## 6. Segurança (mínimo que todo lab respeita)

- Segredos e chaves por variável de ambiente ou arquivo fora do repositório; nos testes, valores fixos falsos.
- Segredos de usuário (ex.: semente TOTP) **cifrados em repouso** quando o tema é segurança (AES-GCM com chave vinda de fora); no lab, a chave é fixa de teste e isso é dito.
- Comparação de segredos/códigos em **tempo constante** (`crypto/subtle`, `MessageDigest.isEqual`, `hmac.compare_digest`).
- Proteção contra replay e força bruta quando o tema tem códigos (último passo de tempo usado, limite de tentativas).
- Logs sem segredo, sem token, sem dado pessoal.
- HTTPS em produção; no lab, HTTP local é aceito **só** em debug (ver `GOTCHAS.md`, mobile + backend).

## 7. Observabilidade

| Nível | O quê |
|---|---|
| Lab (sempre) | log estruturado (JSON ou chave=valor) com `request_id`, rota, status, duração; `GET /healthz` |
| Quando o tema pedir | métricas (Prometheus: contadores e histogramas por rota), tracing (OpenTelemetry) propagando `traceparent` do app |
| Staff (teoria/perguntas) | SLOs, alertas por taxa de erro/latência, painéis por versão do app |

## 8. Testes

| Nível | O quê | Exemplos de ferramenta |
|---|---|---|
| Domínio | regras puras, tabelas de casos, vetores de teste das RFCs | `testing` (Go), JUnit/kotest, pytest |
| Transport | handler com servidor em memória: status, corpo, erros, contra os exemplos do contrato | `httptest`, `testApplication` (Ktor), `MockMvc`, `supertest`, `TestClient` |
| Concorrência | N requisições simultâneas, detector de corridas | `go test -race`, `runTest` + `Dispatchers` reais com disputa |
| Integração | banco/fila reais, só se o tema for esse | Testcontainers (ou equivalente da stack) |
| Ponta a ponta (`mobile+backend`) | app no emulador + servidor local | roteiro 🔬 no GUIA |
| Contrato | os exemplos do `openapi.yaml` são lidos pelos testes dos dois lados | fixtures compartilhadas |

Relógio controlado em todos os testes que envolvem tempo. Nada de `sleep` para "esperar o tempo passar".

## 9. Instrumentos típicos (vêm prontos no esqueleto quando o tema usa)

- **Relógio controlável:** interface `Clock` + implementação fixa/manual; em debug, `POST /debug/clock` para avançar o tempo sem mexer no relógio da máquina.
- **Repositório em memória com contadores** (leituras, escritas, conflitos).
- **Middleware de caos:** latência e taxa de erro configuráveis por variável de ambiente ou endpoint de debug.
- **Log de requisições** consultável (`GET /debug/requests`) para o GUIA mostrar o que o app mandou.
- Endpoints `/debug/*` só existem com uma flag de debug ligada.

## 10. Como escalar (as 4 fases, do lado servidor)

| Fase | Forma | Quando |
|---|---|---|
| 1. Lab / MVP | um binário, memória, DI manual | sempre o ponto de partida |
| 2. Produto | banco + migrações, `docker-compose` para dev, config por ambiente, métricas | dados precisam sobreviver ao processo; mais de uma instância |
| 3. Vários times | módulos por domínio (ou serviços), contrato versionado e publicado, testes de contrato no CI | times diferentes mudam partes diferentes |
| 4. Plataforma | gateway, autenticação central, segredos em KMS/Vault, SLOs, deploy progressivo | escala organizacional |

O `ARQUITETURA.md` do projeto diz o que mudaria em cada fase **para aquele tema** (ex.: TOTP: segredo cifrado com KMS, proteção de replay compartilhada entre instâncias via Redis).

## 11. Mobile + backend: a fronteira

| Assunto | Lado Android | Lado servidor |
|---|---|---|
| Contrato | DTOs em `data/remote`, mapeados para o domínio; parse tolerante (campos novos ignorados) | valida entrada; nunca muda significado de campo |
| Tempo | não confie no relógio do aparelho para decisões de segurança; trate erro de relógio | é a referência; tolera desvio configurável |
| Rede | timeout, retry com backoff só para operações idempotentes, estado offline | idempotência, `Retry-After` em 429/503 |
| Segredos | Android Keystore; nunca em `SharedPreferences` puro nem em log | cifrados em repouso; rotação |
| Versões | app antigo continua em produção | compatibilidade com N versões; `min_app_version` quando inevitável |
| Ambiente local | emulador fala com o host por `10.0.2.2` (ou `adb reverse`); HTTP só em debug | endereço e porta por variável de ambiente; `127.0.0.1` em dev (o emulador chega por `10.0.2.2`), `0.0.0.0` só para aparelho físico na rede |

## 12. Desvios conscientes

Como no Android: quando o experimento exige quebrar uma regra (ex.: um endpoint de debug que avança o relógio, estado global para demonstrar corrida), faça-o de propósito e explique no `ARQUITETURA.md` do projeto, com "como seria em produção".
