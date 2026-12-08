# create-lab-handson

Prompts, modelos, esqueletos e scripts que ajudam a criar um laboratório de estudos sobre um determinado assunto: kit para gerar laboratórios hands-on de Android, backend e app + backend (sênior/staff).

Tudo o que uma LLM precisa para transformar um documento de tema (PDF, post, notas) em, no mesmo diretório:
`01_teoria.md` + `02_perguntas_e_respostas.md` + `03_projeto_pratico/` (projeto Android esqueleto que compila + `GUIA.md` passo a passo com checkboxes + README + ARQUITETURA).

## Uso

Na raiz do repositório de estudos, cole no Claude Code:

```text
Siga create-lab-handson/PROMPT.md para <arquivo_fonte>.
```

`<arquivo_fonte>` é o documento do tema (PDF, post, `.md`). Tudo é criado no diretório dele: `01_teoria.md`, `02_perguntas_e_respostas.md` e o projeto em `03_projeto_pratico/`.

**Já tem um projeto Android?** Se houver um na pasta onde o Claude Code foi aberto (ou na do tema), o lab é construído dentro dele: o código vai para `<namespace>.labs.<algolab>`, os documentos para `labs/<algolab>/` e o esqueleto do kit não é usado ([`PROMPT.md` §1.2](PROMPT.md#12-projeto-android-existente)). Para forçar o esqueleto: `Ajustes: use o esqueleto`.

**Arquivos de código soltos** (ex.: um `.kt` ou `.go` ao lado do PDF, fora de um build) também são fonte: o assistente decide se cada um é ponto de partida (vira a versão ingênua e é melhorado), só referência ou descartado, e explica por quê ([`PROMPT.md` §1.3](PROMPT.md#13-arquivos-de-código-soltos)). Os originais nunca são alterados.

Opcional: uma segunda linha `Ajustes: …` (lista em [`PROMPT.md` §6](PROMPT.md#6-ajustes-que-você-pode-pedir)).

**Backend ou app + backend** (o servidor também é assunto):

```text
Siga create-lab-handson/PROMPT_BACKEND.md para <arquivo_fonte>.
```

A LLM identifica a linguagem e o framework do backend pelas fontes (código, título, bibliotecas citadas; regra em [`backend/STACKS.md`](backend/STACKS.md)). No modo app + backend, o projeto tem `backend/`, `android/` e `contrato/`. Fonte fora deste repositório: use o caminho absoluto do kit.

O PROMPT não depende de um tema específico nem de caminhos absolutos. O que é deste repositório/máquina fica em dois arquivos: `REFERENCIAS.md` (labs prontos usados como padrão) e `AMBIENTE_LOCAL.md` (SDK, emuladores). Para usar em outro repositório, copie a pasta e reescreva esses dois.

## Conteúdo

| Arquivo | Para quê |
|---|---|
| [`PROMPT.md`](PROMPT.md) | as instruções: entradas, essência, entregáveis, fases (estudo → plano → solução validada → esqueleto → documentos → fechamento), qualidade, ajustes |
| [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md) | extensão para labs de backend e de app + backend: modo, identificação da stack, layout do projeto, contrato, 🔬 com `curl` e ponta a ponta |
| [`backend/ARQUITETURA_BACKEND.md`](backend/ARQUITETURA_BACKEND.md) | arquitetura padrão do servidor (camadas, contrato, erros RFC 9457, segurança, testes, escala, fronteira com o app) |
| [`backend/STACKS.md`](backend/STACKS.md) | como identificar linguagem e framework; roteiro por stack (Go, Ktor, Spring, Node, Python…) |
| [`ARQUITETURA.md`](ARQUITETURA.md) | arquitetura padrão de todos os projetos: stack, pastas, contrato MVVM+MVI, DI, use cases, escopos, Nav3, testes, como escalar |
| [`arch_android_atualizada.jpeg`](arch_android_atualizada.jpeg) | a imagem de referência da arquitetura (cópia da raiz) |
| [`REFERENCIAS.md`](REFERENCIAS.md) | os labs prontos que servem de padrão de forma, tom e profundidade, e a ordem de grandeza de cada entregável |
| [`GOTCHAS.md`](GOTCHAS.md) | armadilhas de build/teste/emulador já resolvidas; a LLM acrescenta as novas ao fim de cada lab |
| `AMBIENTE_LOCAL.md` | opcional, **fora do git** (`.gitignore`): SDK, AVDs e comandos da sua máquina. Crie o seu; o PROMPT o lê se existir |
| [`modelos/`](modelos/) | formato de `01_teoria`, `02_perguntas_e_respostas`, `GUIA`, `README` e `ARQUITETURA` do projeto (Android e backend) |
| [`esqueleto/`](esqueleto/) | projeto Gradle base (pacote `dev.handson.labkit`) que compila e passa nos testes |
| [`esqueleto_backend/go/`](esqueleto_backend/go/) | backend Go base: `net/http`, relógio injetável, erros RFC 9457, request ID, log `slog`, placeholder 501 com o passo; `go test -race` verde |
| [`scripts/README.md`](scripts/README.md) | **manual dos scripts**: argumentos, flags, variáveis de ambiente, códigos de saída e todas as combinações de uso |
| [`scripts/novo_projeto.sh`](scripts/novo_projeto.sh) | copia o esqueleto Android renomeando pacote, Application, tema e rótulo |
| [`scripts/novo_backend.sh`](scripts/novo_backend.sh) | copia um esqueleto de backend (`go`) renomeando o módulo |
| [`scripts/guia.py`](scripts/guia.py) | gera o `GUIA.md` a partir da solução (`@@M arquivo@@`) e reproduz os passos sobre o esqueleto, compilando e testando cada um |
| [`historico/`](historico/) | versões anteriores do prompt e da arquitetura (a da raiz e a do Background Lab), só para consulta |

## Como o processo funciona

```
pasta do tema (PDFs)                      create-lab-handson/
        │                                  ├─ PROMPT.md  ─── instruções
        ▼                                  ├─ ARQUITETURA.md, GOTCHAS.md, modelos/
  1. Estudo ─────────▶ 01_teoria.md, 02_perguntas_e_respostas.md
  2. Plano ──────────▶ labs, instrumentos × assunto, DI, passos (mostrado no chat)
  3. Solução completa no scratchpad ◀── scripts/novo_projeto.sh + esqueleto/
        build + testes + 💥 validados por mutação + 🔬 no emulador
  4. Esqueleto ──────▶ 03_projeto_pratico/ (só instrumentos + placeholders; compila)
                       ou o projeto Android existente + labs/<algolab>/ (§1.2)
  5. Documentos ─────▶ GUIA.md (scripts/guia.py: código da solução, passos reproduzidos), README.md, ARQUITETURA.md
  6. Fechamento ─────▶ README da raiz, GOTCHAS.md, relatório
```

## Manutenção

- **Atualizar versões:** edite `esqueleto/gradle/libs.versions.toml` (e o `compileSdk`/`gradle-wrapper.properties` se preciso), rode `scripts/novo_projeto.sh <pasta_temporaria>/t testlab TestLab` e `./gradlew :app:assembleDebug :app:testDebugUnitTest` na cópia. Atualize a tabela de stack em `ARQUITETURA.md` §2.
- **Mudar a arquitetura padrão:** edite `ARQUITETURA.md` e, se afetar código, o `esqueleto/`. Os projetos antigos não mudam.
- **Validar o esqueleto (dez/2026):** build + 1 teste verdes com AGP 9.5.3, Gradle 9.9.3, Kotlin 2.5.0, Compose BOM 2026.12.00. Backend Go: `gofmt`, `go vet`, `go test -race` verdes com Go 1.25.6.
- **Nova stack de backend:** depois de um lab bom numa stack sem esqueleto, copie o esqueleto do lab (sem o assunto) para `esqueleto_backend/<stack>/`, acrescente o caso em `scripts/novo_backend.sh` e marque "validado" em `backend/STACKS.md`.
