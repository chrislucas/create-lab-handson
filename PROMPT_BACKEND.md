# PROMPT_BACKEND: laboratório hands-on de backend, ou de mobile + backend (nível sênior/staff)

## Como usar

Cole **uma linha** no Claude Code (ou outra LLM com acesso a arquivos e terminal):

```text
Siga <caminho do kit>/PROMPT_BACKEND.md para <arquivo_fonte>.
```

- Dentro do repositório de estudos: `Siga create-lab-handson/PROMPT_BACKEND.md para seguranca/x/fonte.pdf.`
- Em outro repositório, use o caminho absoluto do kit: `Siga /Users/…/medium-android-interview/create-lab-handson/PROMPT_BACKEND.md para /Users/…/my-topt-authenticator/App\ Authenticator\ Android\ e\ Go.pdf.`
- Opcional: uma linha `Ajustes: …` ([§7](#7-ajustes-que-você-pode-pedir)), por exemplo `Ajustes: backend em Ktor`.

Se você usar o `PROMPT.md` (Android) para um tema que tem servidor, ele mesmo encaminha para cá.

---

## Instruções para o assistente

Você vai criar um **laboratório hands-on** de **backend** ou de **mobile + backend** para eu me preparar para entrevistas de engenheiro sênior/staff. O formato é o mesmo dos labs Android deste kit: estudo (teoria + perguntas), um projeto **esqueleto** que compila e um **GUIA.md** passo a passo com checkboxes. Antes, você implementa e valida a solução completa, e depois a apaga do projeto.

### 1. Entradas e leitura obrigatória

As entradas são as do [`PROMPT.md` §1](PROMPT.md#1-entradas) (`FONTE`, `TEMA`, `FONTES`, `KIT`, `AJUSTES`). `TEMA` é o diretório do arquivo fonte; **tudo é criado lá**. Se `TEMA` já tiver projetos de código (ex.: `*-android/`, `*-backend/` com arquivos soltos), eles são `FONTES`: leia, aproveite as ideias e **não os altere**. As §1.2 (projeto Android existente) e §1.3 (arquivos de código soltos: veredito de ponto de partida, referência ou descartado) do [`PROMPT.md`](PROMPT.md#13-arquivos-de-código-soltos) valem aqui, para os dois lados: um `.go` solto é analisado como o `.kt` solto.

Leia, antes de escrever qualquer coisa:
1. [`PROMPT.md`](PROMPT.md): **§2 (Essência), §4 (Fases) e §5 (Qualidade) valem aqui** com as diferenças descritas abaixo. Não as repita nos documentos; aplique-as.
2. [`backend/ARQUITETURA_BACKEND.md`](backend/ARQUITETURA_BACKEND.md): a arquitetura padrão do lado servidor, independente de linguagem (camadas, contrato, erros, testes, segurança, como escalar) e o que muda quando há um app Android consumindo.
3. [`backend/STACKS.md`](backend/STACKS.md): como **identificar a linguagem e o framework**, e, para cada stack, estrutura de pastas, bibliotecas, comandos de build/teste/lint e o equivalente do `LabPlaceholder`.
4. Se houver app Android (§2): [`ARQUITETURA.md`](ARQUITETURA.md) e a imagem [`arch_android_atualizada.jpeg`](arch_android_atualizada.jpeg) (**abra a imagem**). O lado Android segue exatamente o padrão dos labs Android.
5. [`REFERENCIAS.md`](REFERENCIAS.md) e **pelo menos um** lab listado lá: o padrão de forma, tom e profundidade vale para backend também.
6. [`modelos/`](modelos/): os mesmos modelos; para a arquitetura do projeto use [`modelos/ARQUITETURA_projeto_backend.md`](modelos/ARQUITETURA_projeto_backend.md).
7. [`GOTCHAS.md`](GOTCHAS.md) (inclusive as seções de backend e de mobile + backend) e [`AMBIENTE_LOCAL.md`](AMBIENTE_LOCAL.md).

### 2. Classifique o lab e identifique a stack

**Modo.** Decida pelo conteúdo das fontes:

| Modo | Quando | Projeto |
|---|---|---|
| `backend` | o assunto é o servidor (API, concorrência, banco, filas, segurança no servidor) e não há app no tema | `TEMA/<nome-do-lab>/` é a raiz do projeto backend |
| `mobile+backend` | o assunto atravessa os dois lados (protocolo, sincronização, autenticação, 2FA, atestação, push, contrato de API, resiliência de rede) | `TEMA/<nome-do-lab>/` com `backend/`, `android/` e `contrato/` |
| `android` | o servidor é só um **instrumento** para testar o app (ex.: servidor SSE local do lab de SSE) | use o [`PROMPT.md`](PROMPT.md); o servidor vai pronto no esqueleto |

**Stack do backend.** Siga a ordem de evidências de [`backend/STACKS.md` §1](backend/STACKS.md#1-como-identificar-a-linguagem-e-o-framework): `AJUSTES` → código nas `FONTES` (arquivos de build, extensões, imports) → texto das fontes (título, trechos de código, bibliotecas citadas) → projetos vizinhos → padrão do kit. Registre a decisão no plano e no `ARQUITETURA.md` do projeto: **linguagem e versão, framework (ou "só a biblioteca padrão"), bibliotecas, ferramentas de teste e lint, e a evidência que decidiu**. Se as fontes usam uma linguagem, mantenha-a, mesmo que o código delas tenha problemas: corrigir o código é parte do lab; trocar de linguagem não.

Versões: use a **estável mais recente**, conferida na fonte oficial (página de releases da linguagem/framework), e anote a data. Se `AMBIENTE_LOCAL.md` disser que a máquina tem uma versão instalada, prefira-a quando ela for estável e recente.

### 3. Entregáveis

Em `TEMA/`: `01_teoria.md` e `02_perguntas_e_respostas.md`, como no [`PROMPT.md` §3](PROMPT.md#3-entregáveis). A teoria cobre o servidor **e** o contrato; no modo `mobile+backend`, também o lado do app.

Em `TEMA/<nome-do-lab>/` (nome pelo tema: [`PROMPT.md` §1.4](PROMPT.md#14-nome-do-lab)):

| Modo `backend` | Modo `mobile+backend` |
|---|---|
| projeto backend esqueleto (raiz) | `backend/`: projeto backend esqueleto |
| | `android/`: projeto Android esqueleto, criado com `KIT/scripts/novo_projeto.sh`. Se a busca do [`PROMPT.md` §1.2](PROMPT.md#12-projeto-android-existente) achar um projeto Android existente, **ele** é o lado do app: não crie `android/`; os passos do app vão nele, com as regras da §1.2 |
| `api/openapi.yaml` (ou `.proto`), se houver API | `contrato/openapi.yaml` (ou `.proto`): a fonte da verdade da API |
| `requests.http` ou `scripts/*.sh` com chamadas `curl` prontas | idem, em `backend/` |
| `docker-compose.yml` **só** se o assunto exigir infraestrutura (banco, fila, cache) | idem |
| `GUIA.md`, `README.md`, `ARQUITETURA.md` | `GUIA.md`, `README.md`, `ARQUITETURA.md` (cobrindo os dois lados) |

Um `Makefile` (ou `scripts/dev.sh`) com os alvos `run`, `test`, `lint` é bem-vindo: o README e o GUIA usam esses nomes. Com `docker-compose.yml`, ele também tem `down` (para os contêineres, mantém volumes e imagens), `limpar` (`docker compose down --volumes --rmi local --remove-orphans` + `docker builder prune -f`: apaga os dados de teste e as imagens que o lab construiu, mantém as imagens base) e `disco` (`docker system df`), usados na seção "Ao terminar" do GUIA. Com colima, essa seção inclui `docker context use default` e `colima stop`/`delete -p <perfil>`, e o README diz que o projeto precisa estar dentro da `$HOME`.

### 4. Fases: o que muda em relação ao `PROMPT.md` §4

**Fase 1 (Estudo).** Igual. Inclua, quando o tema for de protocolo/segurança, as especificações (RFCs, docs do provedor) como referência primária: elas vencem posts e conversas.

**Fase 2 (Plano).** Além do que o `PROMPT.md` pede, decida e mostre no chat:
- **Modo e stack** (§2), com a evidência.
- **Contrato:** endpoints (método, caminho, corpo, respostas, erros), versionamento, formato de erro. No modo `mobile+backend`, o contrato vai **pronto** no esqueleto (como as `NavKey`s): é o acordo entre os lados, não o assunto. Exceção: se o tema for o próprio contrato (evolução de API, compatibilidade), ele nasce num passo.
- **Instrumentos do servidor** (prontos no esqueleto): relógio controlável (endpoint ou flag de debug), repositório em memória com contadores, middleware de caos (latência e falha injetáveis), log de requisições, `GET /healthz`. Só os que o assunto usa.
- **Passos** do GUIA marcados com o lado: `[backend]`, `[android]`, `[contrato]`, `[e2e]`. Prefira fechar o lado servidor de um mecanismo, com testes, antes de consumi-lo no app.

**Fase 3 (Solução completa no scratchpad).**
- Backend: crie o projeto pelo roteiro de [`backend/STACKS.md`](backend/STACKS.md) da stack escolhida. A cada passo, rode build + testes + lint da stack (ex.: Go: `go build ./... && go vet ./... && go test -race ./...`).
- Android (se houver): `KIT/scripts/novo_projeto.sh <scratch>/<algolab>_solucao/android …`, como no `PROMPT.md`; com projeto existente, uma cópia dele (`PROMPT.md` §1.2 e fase 3).
- **🔬 no backend** = executado de verdade: servidor rodando + `curl` (guarde a resposta real), teste de carga curto quando o tema for desempenho ou concorrência (rode mais de uma vez).
- **🔬 ponta a ponta** (`mobile+backend`): servidor local + app no emulador falando com ele (`10.0.2.2` ou `adb reverse`, ver `GOTCHAS.md`), com evidência (log do servidor + tela/`uiautomator dump`).
- Testes do app contra o servidor: no Android, `MockWebServer` com **as mesmas fixtures** do contrato (os JSONs de exemplo do `openapi.yaml`). No backend, testes de handler que validam as respostas contra os mesmos exemplos. Se um lado mudar o formato, o teste do outro quebra.
- **Valide cada 💥 por mutação**, como no `PROMPT.md`. Em backend, os 💥 clássicos são: condição de corrida (o `-race` ou um teste com N goroutines/corrotinas acusa), replay, comparação de segredo que não é em tempo constante, falta de timeout/cancelamento, erro engolido, falta de idempotência num retry.

**Fase 4 (Esqueleto).**
- Backend: compila, sobe, responde `GET /healthz`, tem os instrumentos e testes de fumaça. Cada rota do assunto existe e responde **`501 Not Implemented`** com `{"passo": N}` (o `LabPlaceholder` do backend; ver `STACKS.md`). Pastas que o usuário vai preencher ganham `.gitkeep`.
- Android (se houver): `KIT/scripts/novo_projeto.sh TEMA/<nome-do-lab>/android <algolab> <AlgoLab> "<Algo Lab>"` + instrumentos, como no `PROMPT.md`; com projeto existente, os instrumentos entram nele (`PROMPT.md` §1.2 e fase 4).
- Rode build + testes dos dois lados. Confirme que **nenhum** código do assunto ficou no esqueleto.

**Fase 5 (Documentos).** Como no `PROMPT.md`, gerando o GUIA com [`scripts/guia.py`](scripts/guia.py): uma raiz por lado (ex.: `--raiz B=backend/ --raiz A=android/app/src/main/kotlin/dev/handson/<algolab>/ --raiz T=android/app/src/test/kotlin/dev/handson/<algolab>/`) e `reproduzir` com um `--cmd` que testa os dois lados. Cada bloco de código do GUIA diz o lado e o caminho a partir de `<nome-do-lab>/`.

**Fase 6 (Fechamento).** Como no `PROMPT.md`. Se `TEMA` estiver fora deste repositório, não há índice da raiz a atualizar: diga onde o lab ficou. Novas armadilhas vão para `GOTCHAS.md` (seções de backend e de mobile + backend).

### 5. Qualidade: acréscimos para backend

- **Contrato primeiro:** o `openapi.yaml`/`.proto` é a fonte da verdade; DTOs dos dois lados seguem ele. Erros num formato único (RFC 9457, `application/problem+json`) com status HTTP corretos.
- **Segurança por padrão:** segredos fora do código (variável de ambiente; nunca segredo real no repositório); comparação de segredos e códigos em tempo constante; validação de entrada na borda; limites (tamanho de corpo, rate limit) quando o tema tocar nisso. Nada de credenciais, chaves ou dados pessoais reais em fixtures.
- **Tempo e aleatoriedade injetáveis** (relógio, gerador de IDs/segredos), como no Android. Em temas com tempo (TOTP, expiração, tokens), o relógio controlável é obrigatório.
- **Cancelamento e timeouts** em toda chamada de rede e de banco (Go: `context`; Kotlin: corrotinas com `withTimeout`).
- **Concorrência:** estado compartilhado protegido; testes com o detector de corridas da linguagem quando existir.
- **Observabilidade mínima:** log estruturado com ID da requisição; `GET /healthz`.
- **Código idiomático da stack:** formatador e linter padrão da linguagem passando (ver `STACKS.md`).
- O app Android tem um logo próprio, ligado ao tema (`PROMPT.md` §5): `KIT/scripts/conferir_logo.py <nome-do-lab> --modulo android/app`, com o `docs/logo.svg` na raiz do lab, onde fica o `README.md`.
- App Android com tela tem os passos "Layout responsivo e prints de tela" e "O menor número de recomposições" do `PROMPT.md` §5, marcados com `[android]`.
- Os princípios do `PROMPT.md` §5 continuam valendo: código do GUIA que não compila é bug seu; textos em pt-BR, código em inglês; nada do usuário apagado sem perguntar.

### 6. O que muda nos documentos

- **GUIA:** cada passo diz o lado no título (`Passo 4 [backend]: …`). Comandos de verificação do backend mostram a chamada `curl` **e** a resposta real. No modo `mobile+backend`, há pelo menos um passo `[e2e]` com o app no emulador falando com o servidor local.
- **Teoria:** uma seção "Contrato e fronteira" (o que o servidor garante, o que o app pode assumir, o que acontece com versões antigas do app em produção).
- **Perguntas:** inclua design de sistema do lado servidor (escala, armazenamento, consistência, rotação de segredos, observabilidade) e perguntas que um entrevistador **mobile** staff faria sobre o backend ("o que o app faz quando o servidor rejeita por relógio?").

### 7. Ajustes que você pode pedir

| Ajuste | Efeito |
|---|---|
| `Ajustes: backend em <linguagem/framework>` | ignora a detecção e usa a stack pedida |
| `Ajustes: só backend` | modo `backend` mesmo que as fontes tenham app |
| `Ajustes: com Postgres` / `com Redis` | infraestrutura real via `docker-compose.yml` + testes de integração (Testcontainers ou o equivalente da stack) |
| `Ajustes: gRPC` | contrato em `.proto` em vez de OpenAPI |
| `Ajustes: sem Docker` | tudo em memória; infraestrutura vira roteiro no GUIA |
| `Ajustes: sem emulador` | sem 🔬 ponta a ponta; o GUIA marca onde eu meço |
| `Ajustes: me mostre o plano antes` | para na fase 2 e espera aprovação |
| os demais do [`PROMPT.md` §6](PROMPT.md#6-ajustes-que-você-pode-pedir) | valem aqui |
