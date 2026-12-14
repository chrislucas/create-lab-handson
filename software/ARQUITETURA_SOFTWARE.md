# Arquitetura padrão de um lab de software

> Lido pelo [`PROMPT_SOFTWARE.md`](../PROMPT_SOFTWARE.md). Vale para qualquer linguagem; a tradução para cada uma (pastas, comandos, bibliotecas) está em [`LINGUAGENS.md`](LINGUAGENS.md).
> O `ARQUITETURA.md` de cada projeto escreve só o que é **dele** e linka para cá.

---

## 1. Princípio

Um lab de software é uma **biblioteca pequena e pura** (o assunto) cercada de **instrumentos** que a deixam visível: uma CLI de experimentos, contadores, *trace*, gerador com semente, oráculo e *benchmark*. O usuário escreve a biblioteca; o kit entrega o resto.

```
                 ┌──────────────────────────── CLI (lab) ────────────────────────────┐
                 │  lista e roda experimentos · --seed · --trace · --no-counters       │
                 └──────────────┬────────────────────────────────────────────────────┘
                                │ Env (saída, args, Rng, Counters, Tracer)
                 ┌──────────────▼──────────────┐
                 │ experiments                 │  monta a entrada, chama o núcleo, imprime
                 │ (um por "tela" do lab)      │  resultado, contadores e trace
                 └──────┬───────────────┬──────┘
                        │               │
          ┌─────────────▼───┐   ┌───────▼──────────────┐
          │ aplicações      │   │ variantes             │  ingênua × otimizada, heurística A × B:
          │ (reduções:      │   │ (mesmo contrato)      │  escolhidas por argumento
          │ sudoku → núcleo)│   └───────┬──────────────┘
          └─────────┬───────┘           │
                    └────────┬──────────┘
                    ┌────────▼────────┐        ┌────────────────────────────────────┐
                    │ núcleo          │◀──────▶│ instrument (pronto no esqueleto):   │
                    │ (o assunto:     │ hooks  │ Counters · Tracer · Rng · Bench ·   │
                    │ puro, sem I/O)  │        │ forAll                              │
                    └─────────────────┘        └────────────────────────────────────┘
```

| Camada | O que mora aqui | Quem escreve | Regra |
|---|---|---|---|
| **núcleo** | representação, operações primitivas, o algoritmo | o usuário (GUIA) | puro e determinístico: sem I/O, sem relógio, sem aleatoriedade escondida |
| **variantes** | versões comparáveis do núcleo | o usuário | mesma interface/função com um parâmetro (`Variant`/`Strategy`), para trocar uma variável por vez |
| **aplicações** | reduções de problemas reais ao núcleo (codificar → resolver → decodificar) | o usuário | o núcleo não conhece a aplicação; a aplicação valida a resposta decodificada |
| **experiments** | as entradas da CLI | esqueleto (placeholders) → usuário | só orquestram: ler argumentos, montar a instância, chamar, imprimir |
| **instrument** | contadores, *trace*, gerador, *benchmark*, teste de propriedade | kit (pronto) | desligados não custam nada; nunca mudam o resultado |
| **lab** | contrato do experimento, registro, CLI, placeholder | kit (pronto) | igual em todas as linguagens (mesmas opções, mesmos códigos de saída) |

## 2. Instrumentos prontos

| Instrumento | Para quê | Regras de uso |
|---|---|---|
| `Counters` | contar operações (comparações, nós visitados, *updates* de links) | nomes como constantes do núcleo; **compare algoritmos por contadores**, que são determinísticos e iguais em todas as linguagens |
| `Tracer` | ver o algoritmo andar em entradas pequenas, indentado pela profundidade | mensagem montada só se ligado (closure/lambda; em Go, teste `tr != nil` no laço quente); limite de eventos |
| `Rng` (SplitMix64) | gerar instâncias, embaralhar, sortear | **mesma semente → mesma sequência em todas as linguagens e em todos os alvos KMP** (vetores de teste iguais); não use o `Random` da plataforma nos testes |
| `Bench` / `measure` | comparar versões na CLI (aquecimento, N execuções, mediana) | é para comparação na mesma máquina; números sérios com a ferramenta da linguagem (`go test -bench` + `benchstat`, JMH, criterion) |
| `forAll` | propriedade em N casos gerados com semente | a falha diz índice, semente e caso; o caso mínimo vira teste de regressão |
| `Pending(N)` / `pending(N)` | placeholder que aponta o passo do GUIA | a CLI sai com código 3 e diz o passo |

Códigos de saída da CLI: `0` ok, `1` falha, `2` uso, `3` pendente.

## 3. Como o núcleo recebe os instrumentos

Por parâmetro, nunca global:

```
solve(problem, options)            options = { variant, counters = OFF, tracer = OFF }
```

- O núcleo chama `counters.inc(NODES)` sem testar se está ligado: desligado é *no-op*.
- O *benchmark* passa os instrumentos desligados: o número medido é o do algoritmo.
- Teste de contador ("com MRV, o sudoku X visita ≤ N nós") é **teste de regressão de desempenho** determinístico: pega a heurística desligada sem depender de relógio.
- Variante e instrumentos no mesmo objeto de opções evitam explosão de assinaturas.

## 4. Estratégia de testes

| Nível | O quê | Exemplo (Dancing Links) |
|---|---|---|
| exemplo | os casos das fontes, com a resposta delas | a matriz de 7 colunas (A–G) do artigo do Knuth: a única cobertura é formada pelas linhas `A D`, `B G` e `C E F` |
| invariante | o que vale antes e depois de cada operação | após `cover(c)` + `uncover(c)`, a estrutura é idêntica à de antes (compare um *snapshot*) |
| propriedade × oráculo | `forAll` com instâncias pequenas aleatórias contra a força bruta | número de soluções do DLX = número de subconjuntos que cobrem exatamente (força bruta 2ⁿ) |
| aplicação | instâncias conhecidas, verificadas de fora | sudoku com solução única conhecida; N-rainhas: 92 soluções para n = 8 |
| contador | regressão de desempenho determinística | com MRV, o sudoku "difícil" de `testdata/` visita ≤ N nós; sem MRV, mais de 10× |
| *benchmark* | não é teste; vira tabela no GUIA (🔬) | DLX × força bruta × *backtracking* simples, por tamanho |

Regras: sementes fixas; `n` da propriedade escolhido para a suíte rodar em segundos (anote o tempo com 1.000 casos na solução); instâncias de `testdata/` em texto simples, com a origem citada; o oráculo é **óbvio** (se ele precisa de teste, está esperto demais).

## 5. Medição

- **Contadores primeiro**, tempo depois. Tabela de crescimento: `n`, contador principal, tempo mediano, razão entre linhas. É ela que confirma (🔬) ou desmente a complexidade da teoria.
- **Tempo:** aquecimento (JVM: JIT), várias execuções, mediana e espalhamento, *build* otimizado (Rust `--release`; Go normal; JVM sem *debugger*). Anote máquina, sistema e versão. Diferença menor que o espalhamento não é diferença.
- **Memória**, quando o tema for estrutura de dados: bytes por elemento (Go: `testing.AllocsPerRun`/`-benchmem`; JVM: JOL ou `Runtime` antes/depois com aviso; Rust: `size_of` + contagem manual).
- **Perfil** só para explicar um número, não para descobri-lo às cegas: `pprof` (Go), JFR / async-profiler (JVM), `perf` / `cargo flamegraph` (Rust).

## 6. Estrutura de pastas (forma geral)

```
<raiz do projeto>/
├── <build>                 go.mod · build.gradle.kts · Cargo.toml (+ Makefile com list/run/test/lint/bench)
├── testdata/               instâncias e respostas esperadas (texto)
├── problemas/              ✅ juiz.py · uma pasta por problema de 04_problemas.md (testes/NN.in + NN.out)
└── <código>/
    ├── lab/                ✅ contrato, registro, CLI, placeholder
    ├── instrument/         ✅ Counters, Tracer, Rng, Bench, forAll
    ├── experiments/        ✅ registro com placeholders → o usuário preenche
    ├── <núcleo>/           passo 1… o assunto (ex.: dlx/)
    └── <aplicação>/        passo N… reduções (ex.: sudoku/, queens/)
```

`problemas/` fica fora do código do lab: cada solução é um arquivo único no formato do juiz (`Main.kt`, `Main.java`, `main.go`, `main.rs`), que não importa nada do lab.

O nome das pastas do núcleo e das aplicações sai do tema (`dlx`, `sudoku`), não de camadas genéricas (`domain`, `service`). Projetos grandes podem separar o núcleo num módulo próprio (biblioteca) e a CLI noutro.

**KMP e CMP** já nascem assim: o `<código>` acima é o `core/src/commonMain/kotlin/dev/handson/<algolab>/` (Kotlin puro, um alvo por plataforma) e a CLI é o módulo `:cli` (JVM). O CMP soma a camada **ui** no `:shared`: `LabViewModel` (estado + eventos), `LabContent` e as visualizações dos passos. Ela só **lê** estados do núcleo e chama os experimentos, e nunca tem regra do algoritmo. As cascas `androidApp/`, `desktopApp/`, `webApp/` e `iosApp/` só chamam `App()`. Detalhes em [`LINGUAGENS.md` §5.1–5.2](LINGUAGENS.md#51-kotlin-multiplatform-kmp).

## 7. Versão de competição e juiz local

A biblioteca do lab é feita para ser lida, medida e testada. Num juiz online, o mesmo algoritmo vira **um arquivo só**, sem instrumentos, com arrays de tamanho fixo pelos limites do enunciado e I/O rápido. As duas convivem:

| | Versão do lab | Versão de competição |
|---|---|---|
| Onde | núcleo (`dlx/`, …) | `problemas/<pasta>/Main.kt` (ou `.java`, `main.go`, `main.rs`) |
| Instrumentos | `Counters`, `Tracer` por parâmetro | nenhum |
| Memória | coleções da linguagem, tipos do domínio | arrays paralelos dimensionados pelo enunciado |
| I/O | CLI `lab` | stdin/stdout com leitura rápida (`StreamTokenizer`, `bufio`, leitura do stdin inteiro) |
| Prova de correção | testes, invariantes, `forAll` contra o oráculo | `juiz.py testar` (casos do enunciado + próprios) e `juiz.py estresse` contra o oráculo |

O passo de versão de competição do GUIA prova que as duas dão as mesmas respostas nas instâncias de `testdata/`. O [`juiz.py`](../scripts/juiz.py) (cópia em `problemas/`) compila só quando a fonte muda, roda cada caso com limite de tempo e dá AC/WA/TLE/RE; o modo `estresse` gera entradas com semente, compara com o oráculo e salva o primeiro caso divergente em `testes/`. O tempo dele inclui a partida do processo (na JVM, ~0,1–0,3 s): serve para comparar, não garante AC.

## 8. Como um lab escalaria para uma biblioteca de verdade

| Fase | O que muda |
|---|---|
| 1. lab | núcleo + instrumentos + CLI; API mínima |
| 2. biblioteca | API pública estável e documentada, tipos genéricos, erros tipados, *fuzzing* (Go `testing.F`, `cargo fuzz`, Jazzer), `benchmarks` no CI com limite de regressão |
| 3. produção | concorrência (paralelizar a busca, *work stealing*), memória (arenas, índices em vez de ponteiros), limites (tempo, nós) e cancelamento, observabilidade (contadores viram métricas) |
| 4. ecossistema | versões semânticas, compatibilidade binária, publicação (Maven Central, crates.io, módulo Go), comparação com as alternativas consolidadas |
