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

**Qualquer software: algoritmos, estruturas de dados, sistemas, ferramentas** (Go, Java, Kotlin ou Rust). Passe três caminhos: a descrição do que você quer estudar, as fontes (pasta com PDF/`.txt`/`.md`/código, ou um arquivo com links) e onde criar o lab:

```bash
create-lab-handson/scripts/novo_lab.py <descricao.md> <fontes> <destino> [--linguagem go|java|kotlin|rust|kmp|cmp] [--plano]
```

Labs de algoritmos servem para explorar ideias, entrevistas, aprender e competições: além de teoria, perguntas e GUIA, trazem a versão de competição e `04_problemas.md`, uma escada de problemas reais de juízes online (🟢 1 → 🔴 5) com o juiz local `juiz.py` (AC/WA/TLE/RE e teste de estresse contra o oráculo).

O script faz o inventário das fontes e abre o Claude Code no destino seguindo [`PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md), que encaminha para o prompt Android ou de backend quando o tema for desses tipos. Se o destino já for um projeto (ex.: um Gradle Kotlin/JVM recém-criado), o lab é construído dentro dele. Modelo da descrição: [`modelos/DESCRICAO.md`](modelos/DESCRICAO.md). Sem o script: [`PROMPT_SOFTWARE.md` → Como usar](PROMPT_SOFTWARE.md#como-usar).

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
| [`modelos/`](modelos/) | formato de `01_teoria`, `02_perguntas_e_respostas`, `04_problemas` (escada de juízes online), `GUIA`, `README` e `ARQUITETURA` do projeto (Android, backend e software) e da descrição passada ao `novo_lab.py` (`DESCRICAO.md`) |
| [`esqueleto/`](esqueleto/) | projeto Gradle base (pacote `dev.handson.labkit`) que compila e passa nos testes |
| [`PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md) | labs de software de qualquer natureza (algoritmos, estruturas de dados, sistemas, linguagens, ferramentas): entradas descrição + fontes + destino, leitura de links, escolha da linguagem, projeto existente no destino, essência para algoritmos (oráculo, contadores, *trace*, reduções) |
| [`software/ARQUITETURA_SOFTWARE.md`](software/ARQUITETURA_SOFTWARE.md) | arquitetura padrão de um lab de software: núcleo puro, variantes, aplicações, experimentos, instrumentos, testes contra oráculo, medição |
| [`software/LINGUAGENS.md`](software/LINGUAGENS.md) | escolha da linguagem e, para Go, Java, Kotlin, Rust, KMP e CMP: estrutura, comandos, testes, *benchmark*, placeholder, parâmetros do `guia.py` |
| [`esqueleto_software/`](esqueleto_software/) | esqueletos `go/`, `java/`, `kotlin/`, `rust/` iguais entre si: CLI `lab` de experimentos, `Counters`, `Tracer`, `Rng` (SplitMix64, mesma sequência em todos), `Bench`, `forAll`, placeholder do passo; build, testes e lint verdes. `kmp/`: o mesmo lab em Kotlin Multiplatform (`:core` em `commonMain`, testado em JVM, Android, iOS e Wasm; `:cli` JVM). `cmp/`: o `kmp` mais uma tela Compose Multiplatform (`:shared`) e os apps Android, Desktop, Web (Wasm) e iOS (Xcode) |
| [`esqueleto_backend/go/`](esqueleto_backend/go/) | backend Go base: `net/http`, relógio injetável, erros RFC 9457, request ID, log `slog`, placeholder 501 com o passo; `go test -race` verde |
| [`scripts/README.md`](scripts/README.md) | **manual dos scripts**: argumentos, flags, variáveis de ambiente, códigos de saída e todas as combinações de uso |
| [`scripts/novo_projeto.sh`](scripts/novo_projeto.sh) | copia o esqueleto Android renomeando pacote, Application, tema e rótulo |
| [`scripts/novo_backend.sh`](scripts/novo_backend.sh) | copia um esqueleto de backend (`go`) renomeando o módulo |
| [`scripts/novo_lab.py`](scripts/novo_lab.py) | **ponto de entrada** de um lab a partir de descrição + fontes + destino: inventário (documentos, links, código, projeto no destino) e o Claude Code aberto com o pedido |
| [`scripts/novo_software.sh`](scripts/novo_software.sh) | copia um esqueleto de software (`go`, `java`, `kotlin`, `rust`) renomeando pacote/módulo/crate e põe o juiz local em `problemas/` |
| [`scripts/juiz.py`](scripts/juiz.py) | juiz local de problemas de juízes online (Kotlin, Java, Go, Rust): casos com limite de tempo, vereditos AC/WA/TLE/RE e estresse contra oráculo |
| [`scripts/limpar.py`](scripts/limpar.py) | **depois** de criar ou estudar um lab: analisa o que pode ser limpo (builds, scratchpads, caches, imagens Android, daemons do Gradle/Kotlin, VMs) e limpa só o que você escolher |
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

## Depois do lab: liberar disco e memória

Criar ou estudar um lab deixa daemons do Gradle e do Kotlin vivos (2 a 4 GB cada), builds, caches e, às vezes, a solução no scratchpad do Claude Code. No macOS, a memória pesa no disco: a swap fica no mesmo volume e cresce até enchê-lo.

```bash
python3 create-lab-handson/scripts/limpar.py --listar                    # só ver
python3 create-lab-handson/scripts/limpar.py --apenas processos,builds   # ao terminar um lab
python3 create-lab-handson/scripts/limpar.py                             # disco acabando: tudo
```

Cada lab também termina com a seção **"Ao terminar: parar e liberar recursos"** no GUIA (resumida no README do projeto): os comandos para parar o que **aquele** lab liga e apagar o que ele ocupa. Com Docker, o padrão é:

```bash
make down                          # para os contêineres; volumes e imagens ficam
make limpar                        # + apaga volumes de teste, imagens construídas e cache de build
docker system df                   # quanto o Docker ainda ocupa
docker context use default         # o colima start troca o contexto de todos os projetos
colima stop -p <perfil>            # devolve CPU e memória; colima delete -p <perfil> apaga a VM inteira
```

O `limpar.py` cobre o que é compartilhado entre labs. O script mostra cada item com tamanho e risco (**seguro** = só recompila ou baixa de novo; **atenção** = leia a nota). Você escolhe os números e confirma. O que está em uso aparece à parte, com o motivo, e não é tocado. Manual: [`scripts/README.md`](scripts/README.md#limparpy).

## Manutenção

- **Atualizar versões:** edite `esqueleto/gradle/libs.versions.toml` (e o `compileSdk`/`gradle-wrapper.properties` se preciso), rode `scripts/novo_projeto.sh <pasta_temporaria>/t testlab TestLab` e `./gradlew :app:assembleDebug :app:testDebugUnitTest` na cópia. Atualize a tabela de stack em `ARQUITETURA.md` §2.
- **Mudar a arquitetura padrão:** edite `ARQUITETURA.md` e, se afetar código, o `esqueleto/`. Os projetos antigos não mudam.
- **Validar o esqueleto (dez/2026):** build + 1 teste verdes com AGP 9.5.3, Gradle 9.9.3, Kotlin 2.5.0, Compose BOM 2026.12.00. Backend Go: `gofmt`, `go vet`, `go test -race` verdes com Go 1.25.6.
- **Esqueletos de software (dez/2026):** `go` (Go 1.25.6: `gofmt`, `go vet`, `go test -race`, 9 testes), `java` (JDK 25, Gradle 9.9.3, JUnit 6.1.3, `-Xlint:all -Werror`, 8 testes), `kotlin` (Kotlin 2.5.0, JDK 25, JUnit 6.1.3, `allWarningsAsErrors`, 8 testes), `rust` (Rust 1.99, edição 2024, `fmt` + `clippy -D warnings`, 8 testes), `kmp` (Kotlin 2.5.0, AGP 9.5.3, JDK 21; 10 testes em cada alvo: JVM, Android host, simulador iOS, Wasm/Node), `cmp` (o `kmp` + Compose Multiplatform 1.13.0; mais 2 testes de ViewModel em cada alvo, com a Web no Chrome, e 2 de UI no Desktop; o app iOS compilado com `xcodebuild` e aberto no simulador). Para validar depois de mexer: `scripts/novo_software.sh <tmp>/x <linguagem> xlab` e `make lint test` (Go, Rust), `./gradlew test` (Java, Kotlin) ou `make test-all` (KMP, CMP) na cópia; o experimento `instrumentos 1000 --seed 42` tem de contar `comparisons 252248` em todos. O `:core` do `kmp` e o do `cmp` são iguais: depois de mexer num, `diff -r esqueleto_software/kmp/core esqueleto_software/cmp/core` (sem `build/`).
- **Nova linguagem de software:** depois de um lab bom numa linguagem sem esqueleto, copie a base do lab (sem o assunto) para `esqueleto_software/<linguagem>/`, acrescente o caso em `scripts/novo_software.sh` e a seção em `software/LINGUAGENS.md`.
- **Nova stack de backend:** depois de um lab bom numa stack sem esqueleto, copie o esqueleto do lab (sem o assunto) para `esqueleto_backend/<stack>/`, acrescente o caso em `scripts/novo_backend.sh` e marque "validado" em `backend/STACKS.md`.
