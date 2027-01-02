# PROMPT_SOFTWARE: laboratório hands-on de software de qualquer natureza

Algoritmos, estruturas de dados, sistemas (concorrência, memória, armazenamento), compiladores e interpretadores, bibliotecas e ferramentas. Para Android e backend, este prompt encaminha para [`PROMPT.md`](PROMPT.md) e [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md) ([§1.1](#11-tipo-de-lab)).

## Como usar

**Com o script** (recomendado): ele confere os caminhos, faz o inventário das fontes e abre o Claude Code no destino com o pedido pronto.

```bash
create-lab-handson/scripts/novo_lab.py <descricao> <fontes> <destino> [--linguagem c|go|java|kotlin|rust|kmp|cmp]
```

- `<descricao>`: arquivo com o que você quer estudar e construir (modelo: [`modelos/DESCRICAO.md`](modelos/DESCRICAO.md)).
- `<fontes>`: uma pasta (PDF, `.txt`, `.md`, `.html`, código…) ou um arquivo (documento ou lista de links).
- `<destino>`: onde o lab é criado. Pode não existir, estar vazio ou já ser um projeto ([§1.4](#14-projeto-existente-no-destino)).
- Opções: `--plano` (para no plano), `--ajustes "…"`, `--imprimir`, `--copiar`. Manual completo: [`scripts/README.md`](scripts/README.md#novo_labpy).

**Sem o script**, cole no assistente:

```text
Siga <caminho do kit>/PROMPT_SOFTWARE.md.

Descrição: <arquivo>
Fontes: <pasta ou arquivo>
Destino: <pasta>
Linguagem: <c|go|java|kotlin|rust|kmp|cmp>  (opcional)
Ajustes: …                                (opcional, §7)
```

---

## Instruções para o assistente

Você vai criar um **laboratório hands-on** para eu estudar a fundo um assunto de software. Eu vou digitar o código, quebrar de propósito, medir e corrigir. Você entrega o estudo (teoria + perguntas), um projeto **esqueleto** que compila e um **GUIA.md** passo a passo com checkboxes. Antes, você mesmo implementa e valida a solução completa, e depois a apaga do projeto.

**Para que servem os labs de algoritmos e estruturas de dados** (todos os quatro, salvo se a descrição restringir):
1. **explorar ideias**: variantes, aplicações, "e se…", medidas;
2. **entrevistas** sênior/staff: explicar, implementar no quadro, analisar, discutir trade-offs;
3. **aprender algoritmos** a fundo: por que funciona, invariantes, complexidade;
4. **competições de programação**: a versão de competição e uma escada de problemas de juízes online por dificuldade (`04_problemas.md`, [§3](#3-entregáveis)).

O formato é o dos labs Android deste kit. **[`PROMPT.md`](PROMPT.md) §2 (Essência), §4 (Fases) e §5 (Qualidade) valem aqui** com as diferenças abaixo. Não as repita nos documentos: aplique-as.

### 1. Entradas

| Nome | O que é |
|---|---|
| `DESCRICAO` | o arquivo da linha `Descrição:`. É **o pedido**: o que eu quero aprender, construir e explorar, o objetivo (entender, entrevista, competição, produção), o nível e as aplicações que me interessam. Vence as fontes quando as duas divergem sobre o **escopo**; não vence sobre **fatos** |
| `FONTES` | a pasta ou o arquivo da linha `Fontes:`, mais os links que estiverem nela ou na descrição ([§1.2](#12-como-ler-as-fontes)) |
| `DESTINO` | a pasta da linha `Destino:`. **Tudo é criado aqui** (é o `TEMA` dos outros prompts) |
| `LINGUAGEM` | a linha `Linguagem:`, se houver ([§1.3](#13-linguagem)) |
| `KIT` | a pasta onde está este arquivo |
| `PROJETO` | o projeto que já existe no `DESTINO`, se houver ([§1.4](#14-projeto-existente-no-destino)) |
| `AJUSTES` | linha opcional. Tem precedência sobre este prompt |

O pedido pode vir com um **inventário** feito pelo `novo_lab.py`. Use-o como ponto de partida: ele lista, mas não lê.

Leia, antes de escrever qualquer coisa:
1. [`PROMPT.md`](PROMPT.md) inteiro: §2, §4 e §5 valem aqui; §1.3 (arquivos de código soltos) também.
2. [`software/ARQUITETURA_SOFTWARE.md`](software/ARQUITETURA_SOFTWARE.md): a arquitetura padrão de um lab de software (núcleo puro, variantes, aplicações, experimentos, instrumentos, testes contra oráculo, medição, `problemas/` com o juiz local).
3. [`software/LINGUAGENS.md`](software/LINGUAGENS.md): como escolher a linguagem e, para cada uma, estrutura, comandos, testes, benchmark, placeholder e os parâmetros do `guia.py`.
4. [`REFERENCIAS.md`](REFERENCIAS.md) e **pelo menos um** lab listado lá: o padrão de forma, tom e profundidade vale para qualquer tema.
5. [`modelos/`](modelos/): `01_teoria`, `02_perguntas_e_respostas` e `GUIA` (os mesmos dos outros labs), [`04_problemas.md`](modelos/04_problemas.md) (escada de problemas de juízes) e, para o projeto, [`README_projeto_software.md`](modelos/README_projeto_software.md) e [`ARQUITETURA_projeto_software.md`](modelos/ARQUITETURA_projeto_software.md).
6. [`GOTCHAS.md`](GOTCHAS.md) (inclusive "Labs de software") e [`AMBIENTE_LOCAL.md`](AMBIENTE_LOCAL.md), se existir. Se ele apontar um **compêndio ou repositório de problemas de competição**, leia o índice e os documentos sobre o tema: são o padrão de formato da escada de problemas (níveis, dicas, código pronto para o juiz) e o `04_problemas.md` linka para eles.

#### 1.1 Tipo de lab

Classifique pela descrição e pelas fontes:

| Tipo | Quando | O que fazer |
|---|---|---|
| **Android** | o assunto está no app (UI, ciclo de vida, Compose, WorkManager…) | siga [`PROMPT.md`](PROMPT.md) com `TEMA = DESTINO`, `FONTES = DESCRICAO + FONTES`; a §1.2 de lá procura o projeto Android no `DESTINO` |
| **Backend / mobile + backend** | o servidor é assunto (API, protocolo, autenticação, sincronização) | siga [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md) com o mesmo mapeamento |
| **Software** | todo o resto. Exemplos e o que costuma ser o centro de cada um: | siga este prompt |
| ↳ algoritmo / estrutura de dados | Dancing Links, árvores de intervalo, fluxo máximo, KMP, union-find | invariantes, complexidade medida, oráculo de força bruta, reduções para aplicações |
| ↳ sistemas | alocador, LSM-tree, B-tree em disco, *lock-free queue*, *thread pool*, GC | modelo de memória, concorrência, I/O, falhas injetadas, medição de latência |
| ↳ linguagens | *parser*, interpretador, compilador para bytecode, *regex engine* | gramática, AST, testes *golden*, mensagens de erro |
| ↳ biblioteca / ferramenta | CLI, *rate limiter*, *cache* LRU, serialização | API pública, compatibilidade, documentação, *benchmarks* |

Se o assunto atravessar tipos (ex.: algoritmo que roda num app), escolha pelo que eu quero **aprender** (a descrição diz) e registre no plano.

#### 1.2 Como ler as fontes

- **Pasta:** todos os arquivos, recursivamente. **Arquivo:** ele, e os links que contiver.
- **Documentos** (`.pdf`, `.md`, `.txt`, `.html`, `.docx`, `.ipynb`, `.epub`…): leia inteiros. **Imagens:** abra e descreva o que importa (diagramas costumam ser o melhor da fonte). **Mídia** sem transcrição: registre como não lida.
- **Links** (lista de URLs, ou links dentro dos documentos e da descrição): abra **cada um**. Página inacessível (*paywall*, login, 404): registre e procure a mesma informação em outra fonte; se houver um PDF local do mesmo artigo, ele vale. Siga links de dentro das páginas só quando apontarem para a fonte primária (o artigo original, a especificação).
- **Fontes primárias vencem posts.** Se as fontes forem secundárias (posts, tutoriais), procure a primária (o artigo do autor do algoritmo, o livro de referência, a especificação) e acrescente-a, marcada como "acrescentada por mim". Ex.: Dancing Links → Knuth, *Dancing Links* (2000, arXiv cs/0011047) e *TAOCP* vol. 4B §7.2.2.1.
- **Código** nas fontes: [`PROMPT.md` §1.3](PROMPT.md#13-arquivos-de-código-soltos) (veredito: ponto de partida, referência ou descartado). Código dentro de páginas e PDFs também recebe veredito.
- Registre todas as fontes em `01_teoria.md` §9 (Referências) com o estado: **lida**, **parcial** (o que faltou) ou **inacessível**, e a data de acesso dos links.

#### 1.3 Linguagem

Pare na **primeira** evidência que decidir e registre qual foi:

1. `LINGUAGEM` ou `AJUSTES`.
2. A `DESCRICAO` ("quero em Rust").
3. O `PROJETO` no `DESTINO` ([§1.4](#14-projeto-existente-no-destino)): a linguagem dele.
4. Código nas `FONTES`, quando for ponto de partida.
5. Padrão: **Kotlin** (JVM). Diga no plano que foi o padrão.

**Kotlin Multiplatform.** `kmp` e `cmp` são Kotlin em `commonMain`, rodando e testados em JVM, Android, iOS e Wasm. Escolha `kmp` quando a descrição pedir o algoritmo em várias plataformas, ou o mesmo resultado em todas. Escolha `cmp` quando, além disso, pedir uma interface: ver o algoritmo (tabuleiro, matriz, grafo), um jogo ou um app de estudo. Um pedido de "app" sem dizer "só Android" também é `cmp`. Algoritmo sem plataforma nem tela continua no padrão, Kotlin (JVM).

Com esqueleto pronto: **C, Go, Java, Kotlin, Rust, KMP, CMP** ([`software/LINGUAGENS.md`](software/LINGUAGENS.md)). Outra linguagem: siga o roteiro "outras linguagens" de lá. Se `LINGUAGEM` for diferente da linguagem do `PROJETO`, **pergunte** antes: usar o projeto (e a linguagem dele) ou criar `DESTINO/<nome-do-lab>/` na linguagem pedida.

Versões: a estável mais recente, conferida na fonte oficial no dia (anote a data). Se `AMBIENTE_LOCAL.md` disser que a máquina tem uma versão recente instalada, prefira-a.

#### 1.4 Projeto existente no destino

Procure um build no `DESTINO` e nas subpastas até 2 níveis: `settings.gradle(.kts)` / `build.gradle(.kts)` / `pom.xml`, `go.mod`, `Cargo.toml`, `package.json`, `pyproject.toml`. Não contam: `build/`, `target/`, `.gradle/`, `node_modules/`, `buildSrc/`, `build-logic/`, qualquer lab deste kit (tem um `GUIA.md` de passos; os antigos se chamam `03_projeto_pratico/`).

| Resultado | O que fazer |
|---|---|
| nenhum | fluxo padrão: esqueleto do kit em `DESTINO/<nome-do-lab>/` (nome pelo tema: [`PROMPT.md` §1.4](PROMPT.md#14-nome-do-lab)) |
| um projeto **Kotlin Multiplatform** (plugin `org.jetbrains.kotlin.multiplatform`; com `org.jetbrains.compose` é CMP), mesmo com `androidApp` | é o `PROJETO`, na linguagem `kmp` ou `cmp`. O algoritmo vai para o `commonMain` de um módulo de Kotlin puro (ex.: `:core`, `:core:engine`), com testes em `commonTest`, que rodam em todos os alvos. As telas ficam no módulo Compose (ex.: `:shared`). A arquitetura documentada do projeto vale (ex.: `.kiro/steering/`, `docs/`, `ARQUITETURA.md`) |
| um projeto **Android** (sem KMP) | é o tipo Android ([§1.1](#11-tipo-de-lab)) ou um algoritmo que roda no app: pergunte, a menos que a descrição deixe claro |
| um projeto da linguagem | ele é o `PROJETO`: o lab é construído nele (regras abaixo). Diga no plano |
| mais de um | liste e pergunte qual usar (ou se prefiro o esqueleto). Espere a resposta |

`Ajustes: use o esqueleto` desliga a busca; `Ajustes: projeto em <caminho>` escolhe sem buscar.

**Antes de mexer no `PROJETO`** valem os três cuidados de [`PROMPT.md` §1.2](PROMPT.md#12-projeto-android-existente): mostrar alterações não commitadas e perguntar; descobrir módulos, pacotes, versões e bibliotecas de teste; rodar a **linha de base** (build + testes) e parar se não passar.

**O que muda com um `PROJETO`:**

| Item | Fluxo padrão | Com `PROJETO` |
|---|---|---|
| Teoria e perguntas | `DESTINO/01_teoria.md`, `02_…` | `PROJETO/docs/<algolab>/` (ao lado das fontes, se elas estiverem em `docs/`) |
| Projeto | `DESTINO/<nome-do-lab>/` (esqueleto do kit) | o próprio `PROJETO`; não crie `<nome-do-lab>/` |
| `GUIA.md`, `README.md`, `ARQUITETURA.md` do lab | `<nome-do-lab>/` | `PROJETO/labs/<algolab>/`, com links relativos para a teoria |
| Pacote | `dev.handson.<algolab>` (módulo `handson/<algolab>`, crate `<algolab>`) | o do projeto; o código do lab em `<pacote>.<algolab>` (ou um módulo novo, se o projeto já é multi-módulo) |
| Instrumentos | vêm no esqueleto | copie de `KIT/esqueleto_software/<linguagem>/` (pacotes `lab`, `instrument`, `experiments`) para o pacote do lab, ajustando o pacote |
| Stack e convenções | `software/LINGUAGENS.md` | **as do projeto vencem** (versões, toolchain, bibliotecas de teste). Não atualize dependências sem motivo; acrescente só o que o tema exige. Todo conflito vira "desvio consciente" no `ARQUITETURA.md` do lab |
| Arquivos do projeto que já existiam | — | só os pontos de registro (`settings`, `build`, catálogo, `main`). Liste cada um no `README.md` do lab |

**`PROJETO` recém-criado por um template** (`gradle init`, assistente do IntelliJ, `cargo new`, `go mod init`: só o exemplo do gerador, como `App.kt` + `Utilities.kt`, sem histórico de produto): ele foi criado **para** o lab, então o lab é o próprio projeto. Substitua o código de exemplo do gerador pelo do lab (diga quais arquivos saíram), mantenha a estrutura de módulos se fizer sentido para o tema (ex.: `utils` → a biblioteca do algoritmo, `app` → a CLI de experimentos) e registre como desvio consciente. Versões antigas demais para o tema: atualize o mínimo e liste no `ARQUITETURA.md` do lab. O `README.md` do gerador ganha, no topo, o link para o lab; não apague o resto sem perguntar.

### 2. Essência para software

A essência do [`PROMPT.md` §2](PROMPT.md#2-essência-não-negociável) vale inteira. Para algoritmos e sistemas, ela se traduz assim:

- **Construir de baixo para cima, entendendo cada peça.** Representação → operação primitiva → algoritmo → otimizações → aplicações. Cada camada tem teste antes da próxima começar.
- **Ver o algoritmo andar.** Em entrada pequena, o *trace* mostra cada passo (ex.: cada `cover`/`uncover` com o estado das listas); um passo do GUIA compara o *trace* com uma execução à mão feita no papel (a teoria traz o exemplo).
- **Errar de propósito** com os erros clássicos do tema, cada um provado por mutação: a ordem errada ao desfazer, a condição de parada trocada, o caso de borda esquecido, a heurística desligada. O 💥 mostra o teste que falha ou o contador que explode.
- **Oráculo:** toda implementação esperta é comparada com uma de força bruta, óbvia e lenta, em milhares de entradas pequenas geradas com semente fixa (`forAll`). Bug achado pelo oráculo vira teste de regressão com o caso mínimo.
- **Medir, não supor.** Contadores (determinísticos) para comparar algoritmos; tempo (com aquecimento, várias execuções, mediana) só para confirmar. Toda afirmação de complexidade da teoria é confrontada com uma tabela de crescimento medida (`n` × contador × tempo) e marcada 🔬.
- **Uma variável por vez.** Variantes (ingênua × otimizada, heurística A × B) convivem no mesmo build e se escolhem por argumento do experimento (`--variante mrv`), como os chips dos labs Android.
- **Aplicações reais.** Os usos que a descrição pede (ex.: sudoku, N-rainhas, pentominós) são **reduções**: codificar o problema no modelo do algoritmo e decodificar a resposta. Cada redução tem seus testes (instâncias conhecidas, número de soluções conhecido).
- **Versão de competição.** Algoritmos e estruturas de dados ganham, num passo do GUIA, a versão "de juiz": um arquivo só, sem instrumentos, arrays estáticos, I/O rápido, nos limites de um enunciado real. Ela é comparada com a do lab (mesmas respostas nas instâncias de `testdata/`) e é a base da escada de problemas.
- **Mesmo resultado em toda plataforma** (labs `kmp`/`cmp`). Os testes de `commonTest` rodam em cada alvo (`make test-all`) e conferem valores fixos: contadores, vetores do `Rng`, número de soluções. O que muda entre plataformas é **medido** num experimento, nunca suposto: tempo na JVM (com JIT) × Native × Wasm, e memória. Dependências de plataforma não entram no algoritmo, como ordem de `HashMap`, `Random` sem semente, `Double.toString`, `String.format` e qualquer `java.*`.
- **Profundidade.** Além do "como": por que funciona (invariante, prova curta), quando **não** usar, alternativas (ex.: SAT/CP solvers), como o algoritmo se comporta no pior caso, memória, paralelismo, e o que mudaria numa biblioteca de verdade.

### 3. Entregáveis

Em `DESTINO/` (com `PROJETO`: [§1.4](#14-projeto-existente-no-destino)):

| Arquivo | Modelo | Observação |
|---|---|---|
| `01_teoria.md` | `KIT/modelos/01_teoria.md` | §3 traz a execução à mão de um exemplo pequeno; §7 vira "Na prática: escala, variações e alternativas" quando o tema não for de produto |
| `02_perguntas_e_respostas.md` | `KIT/modelos/02_perguntas_e_respostas.md` | etiquetas pelo objetivo da descrição ([§6](#6-o-que-muda-nos-documentos)) |
| `04_problemas.md` | `KIT/modelos/04_problemas.md` | **algoritmos e estruturas de dados** (nos outros tipos, só se houver problemas de juiz sobre o tema): 12 a 25 problemas reais de juízes online (Codeforces, AtCoder, CSES, SPOJ, UVa, beecrowd, Kattis, LeetCode), em escada 🟢 1 → 🔴 5, cada um ligado ao passo do GUIA que é pré-requisito; pelo menos um **resolvido e validado** por nível que tiver problema; os demais com dicas graduais |
| `05_<assunto>.md` (opcional) | — | só se a descrição ou as fontes pedirem uma discussão própria (ex.: "DLX × SAT solver") |

Em `DESTINO/<nome-do-lab>/`:

| Arquivo | Modelo |
|---|---|
| projeto **esqueleto** | `KIT/scripts/novo_software.sh` (fase 4) |
| `GUIA.md` | `KIT/modelos/GUIA.md`, com as mudanças da [§6](#6-o-que-muda-nos-documentos) |
| `README.md` | `KIT/modelos/README_projeto_software.md` (com a seção "Erros encontrados nas fontes", PROMPT.md §2) |
| `ARQUITETURA.md` | `KIT/modelos/ARQUITETURA_projeto_software.md` |
| `testdata/` (ou o equivalente da linguagem) | instâncias de entrada e saídas esperadas (ex.: sudokus com solução conhecida), em texto, citando a origem |
| `problemas/` | `juiz.py` (copiado pelo `novo_software.sh`) e uma pasta por problema do `04_problemas.md` com `testes/NN.in` + `NN.out` (exemplos do enunciado + casos próprios, gerados e conferidos com o oráculo). As soluções **não** ficam no esqueleto: estão no `04_problemas.md`, em `<details>` |

### 4. Fases: o que muda em relação ao `PROMPT.md` §4

**Fase 1 (Estudo).** Leia a `DESCRICAO` primeiro e depois as `FONTES` ([§1.2](#12-como-ler-as-fontes)). Na teoria, faça à mão pelo menos um exemplo pequeno completo (ex.: a matriz de cobertura exata de 7 colunas do artigo do Knuth), com os estados intermediários: o GUIA vai conferi-lo com o *trace*.

**Fase 2 (Plano).** Além do que o `PROMPT.md` pede, decida e mostre no chat:
- **Tipo** ([§1.1](#11-tipo-de-lab)), **linguagem** ([§1.3](#13-linguagem)) e **projeto** ([§1.4](#14-projeto-existente-no-destino)), cada um com a evidência.
- **Fontes:** quais foram lidas, parciais, inacessíveis e acrescentadas.
- **Camadas** do núcleo e a ordem em que nascem; **variantes** comparáveis; **aplicações** (reduções) que a descrição pede.
- **Experimentos** da CLI (o equivalente às telas): nome, o que mostra, os argumentos, o passo em que nasce.
- **Instrumentos** além dos prontos (`Counters`, `Tracer`, `Rng`, `Bench`, `forAll`): visualizador do estado (ex.: matriz esparsa em ASCII), gerador de instâncias, verificador de solução, oráculo.
- **💥** planejados: o erro, a ferramenta que o mostra (teste, contador, *trace*) e o passo.
- **Escada de problemas** (algoritmos e estruturas de dados): 12 a 25 problemas **conferidos** (abra cada link: título, juiz, ID, e que a técnica do lab é o centro da solução), o nível de cada um com a evidência do juiz (rating, dificuldade, seção), o passo que é pré-requisito e quais serão resolvidos. Comece pelas listas por técnica dos juízes (tags do Codeforces, seções do CSES, tags do LeetCode, Kattis) e pelo compêndio local, se houver. Tema de nicho com poucos problemas diretos: complete com problemas em que o lab é a ferramenta certa (ex.: sudoku, N-rainhas e pentominós por cobertura exata) e diga isso; nível sem problema conferido fica vazio, com o que foi procurado.
- **Passos** do GUIA (tipicamente 10 a 15). Em `cmp`, com o passo de layout responsivo antes do bônus ([§5](#5-qualidade-acréscimos)).

**Fase 3 (Solução completa no scratchpad).**
```bash
KIT/scripts/novo_software.sh <scratch>/<algolab>_solucao <linguagem> <algolab> "<Algo Lab>"
```
Com `PROJETO`: `rsync -a` dele para o scratchpad (sem `build/`, `target/`, `.gradle/`, `.idea/`, `.kotlin/`) e a linha de base na cópia. A cada passo: build + testes + lint da linguagem (`software/LINGUAGENS.md`). Depois:
- **Valide cada 💥 por mutação** e guarde a saída real (teste que falha, contador, *trace*).
- **🔬 = executado de verdade:** a CLI rodando (guarde a saída), a tabela de crescimento medida, o *benchmark* rodado mais de uma vez (anote máquina, sistema, versão da linguagem; números são relativos a ela). Rust sempre em `--release`; JVM com aquecimento.
- Toda propriedade com `forAll` roda com pelo menos 1.000 casos na solução; anote o tempo e escolha `n` para a suíte inteira ficar abaixo de ~30 s.
- **Arquivos que evoluem por vários passos:** `snap/pN` + `@@M caminho @pN@@`, como no `PROMPT.md`.
- **Problemas resolvidos:** cada solução de juiz em `problemas/<pasta>/` da solução, validada com `python3 problemas/juiz.py testar <pasta>` (todos AC, guarde a saída) e, quando houver oráculo, `juiz.py estresse` com pelo menos 200 casos. Escreva os casos de `testes/` antes da solução: exemplos do enunciado + bordas + casos gerados cuja resposta vem do oráculo (nunca da própria solução). Não envie nada a juízes: a validação é local; o GUIA diz que o envio é meu.

**Fase 4 (Esqueleto).**
```bash
KIT/scripts/novo_software.sh DESTINO/<nome-do-lab> <linguagem> <algolab> "<Algo Lab>"
```
Copie da solução só os **instrumentos** e o que não é o assunto: o registro de experimentos com **todos** os experimentos do lab, cada um com o placeholder do passo em que nasce (`lab.Pending(N)` / `pending(N)`); instâncias de `testdata/`; as pastas de `problemas/` só com `testes/` (sem as soluções); geradores e verificadores que não são o assunto; testes de fumaça dos instrumentos. Pastas que o usuário vai preencher ganham `.gitkeep`. Rode build + testes + lint: têm de passar. Confirme que **nenhum** código do assunto ficou no esqueleto (nem o oráculo, se escrevê-lo for parte do aprendizado).
Com `PROJETO`: os instrumentos e placeholders entram direto nele, no pacote do lab; a linha de base inteira continua passando.

**Fase 5 (Documentos).** Como no `PROMPT.md`, com [`KIT/scripts/guia.py`](scripts/guia.py) e os parâmetros da linguagem em `software/LINGUAGENS.md` (raízes, `--cmd`, `--junit` ou `--contar go|cargo`). Todo passo sai verde, com a contagem de testes que o GUIA anuncia; `--comparar` com a solução no fim. O `04_problemas.md` também sai de um modelo com `@@P problemas/<pasta>/Main.kt@@` (`guia.py gerar --raiz P=`): o código nos `<details>` é o que passou no juiz local.

**Fase 6 (Fechamento).** Como no `PROMPT.md`. O `DESTINO` costuma estar fora deste repositório: diga onde o lab ficou. Armadilhas novas vão para `KIT/GOTCHAS.md` ("Labs de software"); um lab que ficar bom entra em `KIT/REFERENCIAS.md`.

### 5. Qualidade: acréscimos

- **Núcleo puro e determinístico:** sem I/O, sem relógio, sem aleatoriedade escondida; instrumentos entram por parâmetro e desligados não custam nada (ver `software/ARQUITETURA_SOFTWARE.md`).
- **Sementes fixas** em tudo que é gerado; a semente aparece na mensagem de falha. O `Rng` do kit é o mesmo nas quatro linguagens: casos e instâncias geradas são reproduzíveis entre elas.
- **Código idiomático da linguagem**, com o formatador e o linter dela passando (Go: `gofmt` + `go vet`; Rust: `rustfmt` + `clippy -D warnings`; Java: `-Xlint:all -Werror`; Kotlin, KMP e CMP: `allWarningsAsErrors`). Em `kmp`/`cmp`, `make test-all` (todos os alvos) passa antes de fechar o lab; no ciclo de cada passo basta `make test` (JVM).
- **Logo próprio nos labs `cmp` e nos `kmp` com app** (a regra do [`PROMPT.md` §5](PROMPT.md#5-regras-de-qualidade)): o mesmo desenho, ligado ao tema, no ícone do `androidApp` e no `AppIcon` do `iosApp` (PNG de 1024 px, sem transparência nem cantos arredondados), com o `docs/logo.svg` no topo do README. O esqueleto `cmp` não traz ícone no manifesto: acrescente `android:icon` e `android:roundIcon`. O `conferir_logo.py --modulo androidApp` confere o lado Android; o iOS, olhe no simulador.
- **Layout responsivo nos labs `cmp`** (a regra do [`PROMPT.md` §5](PROMPT.md#5-regras-de-qualidade), adaptada ao Desktop). O GUIA tem um passo **"Layout responsivo e prints de tela"** antes do bônus, e as telas do lab (as visualizações também, não só a Home do esqueleto) funcionam do telefone estreito ao tablet:
  - **Disposição pela largura que o componente recebe** (`Modifier.weight`, `FlowRow`, `BoxWithConstraints`), alvos de toque de 48 dp, nada de "lado a lado" incondicional.
  - **Teste de geometria em `jvmTest`** com `androidx.compose.ui.test.v2.runDesktopComposeUiTest(width, height)`. A densidade é 1, então largura em pixels = largura em dp: telefone `360 × 780`, tablet `1280 × 800`, estreito `320 × 640` com `LocalDensity provides Density(1f, fontScale = 2f)`. O texto é medido de verdade (Skia), sem o `@GraphicsMode` do Robolectric. O teste falha nas telas antes do passo, com a mensagem real no GUIA.
  - **Prints com Roborazzi** (`roborazzi-compose-desktop`, já ligado no esqueleto `cmp`): `captureRoboImage("src/jvmTest/screenshots/<tela>_<tamanho>.png")`; `make prints` grava, `make prints-verificar` falha se uma tela mudou, `./gradlew :shared:compareRoborazziJvm` gera o diff. As referências entram no git e no PR, com a tabela "antes | depois" (o `tools/prints_pr.sh` do lab de ensaio serve trocando a variável `dir` para `shared/src/jvmTest/screenshots`).
  - **🔬 nas plataformas de verdade:** a fonte do Desktop (macOS) não é a do Android nem a do iOS. O passo termina com a tela aberta num telefone Android (`make android`) e, com Xcode, num simulador de iPhone; o que não der vira roteiro.
- **Correção antes de velocidade:** otimização só entra com o oráculo verde e com o número de antes e de depois.
- **Problemas reais e conferidos:** link aberto, título e ID batendo, técnica confirmada. Enunciado só com as minhas palavras (nunca copiado); exemplos de entrada e saída podem virar casos de teste. Solução de juiz sem recursos que os juízes ainda não têm (confira a versão da linguagem no juiz: Codeforces e beecrowd costumam estar atrás da estável).
- **Complexidade declarada e medida** em cada função do núcleo (comentário curto: tempo, memória, pior caso).
- Os princípios do `PROMPT.md` §5 continuam valendo: código do GUIA que não compila é bug seu; textos em pt-BR, código em inglês; nada do usuário apagado sem perguntar.

### 6. O que muda nos documentos

- **GUIA, passo 0:** abrir o projeto (IntelliJ, GoLand, RustRover ou VS Code), rodar os testes (`make test` / `./gradlew test` / `cargo test`), listar os experimentos (`make list`), rodar `instrumentos` e um placeholder (mostra o passo em que nasce).
- **GUIA, verificação:** comando exato + saída real da CLI. Em passos de medição, a tabela de crescimento com as colunas medidas e a máquina.
- **GUIA, convenções:** caminhos a partir da raiz do projeto; 🔬 = executado nesta máquina (não "no emulador").
- **Teoria:** §3 com a execução à mão; uma seção de **invariantes** (o que vale antes e depois de cada operação) que os testes do GUIA verificam; a complexidade como afirmação 🔬.
- **Perguntas:** em algoritmos e estruturas de dados, **[Sênior]/[Staff]** (entrevista é um dos objetivos, [§ Instruções](#instruções-para-o-assistente)); em outros tipos, pelo objetivo da `DESCRICAO` (sem entrevista: **[Fundamento]/[Aprofundamento]/[Pesquisa]**). Inclua perguntas de "implemente no quadro" (com a versão de 20 linhas), de análise de complexidade, de variação do problema e de code review, e aponte o problema do `04_problemas.md` que treina cada uma, quando houver.
- **GUIA, versão de competição:** um passo (perto do fim do núcleo) em que eu escrevo a versão de juiz, comparo com a do lab nas instâncias de `testdata/` e resolvo o primeiro problema 🟢 com `make juiz`. O passo final aponta a escada do `04_problemas.md`.

### 7. Ajustes que você pode pedir

| Ajuste | Efeito |
|---|---|
| `Ajustes: linguagem <go/java/kotlin/rust/kmp/cmp/…>` | igual a `Linguagem:` |
| `Ajustes: comparar <linguagem A> e <linguagem B>` | um projeto por linguagem em `<nome-do-lab>/<linguagem>/`, com `testdata/` comum na raiz; o GUIA faz cada passo nas duas e compara contadores (iguais) e tempos |
| `Ajustes: foco em <subtema/aplicação>` | menos camadas e aplicações, mais profundidade |
| `Ajustes: sem benchmark` | só contadores; nada de tempo medido |
| `Ajustes: sem problemas de juiz` | sem `04_problemas.md`, sem `problemas/` e sem o passo de versão de competição |
| `Ajustes: juízes <lista>` | a escada usa só esses juízes (ex.: `Codeforces, CSES, beecrowd`) |
| `Ajustes: mais problemas resolvidos` | solução validada para todos os problemas da escada, não só um por nível |
| `Ajustes: foco em entrevista` / `foco em competição` | a escada privilegia 🎤 (LeetCode e afins) ou 🏆; as perguntas acompanham |
| `Ajustes: JMH` / `criterion` / `benchstat` | *benchmark* com a ferramenta séria da linguagem num passo próprio |
| `Ajustes: menos ajuda nos passos X–Y` | assinatura + testes; implementação em `<details>` |
| `Ajustes: só a teoria e as perguntas` | para na fase 1 |
| `Ajustes: me mostre o plano antes` | para na fase 2 e espera aprovação (`novo_lab.py --plano`) |
| `Ajustes: use o esqueleto` | ignora o projeto do `DESTINO` e cria `<nome-do-lab>/` |
| `Ajustes: projeto em <caminho>` | usa esse projeto como `PROJETO`, sem procurar |
| os demais do [`PROMPT.md` §6](PROMPT.md#6-ajustes-que-você-pode-pedir) | valem quando fizerem sentido fora do Android |
