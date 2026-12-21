# Linguagens dos labs de software: como escolher e como montar

> Lido pelo [`PROMPT_SOFTWARE.md`](../PROMPT_SOFTWARE.md) (§1.3 e fases 3–5). A arquitetura (camadas, instrumentos, testes) é a de [`ARQUITETURA_SOFTWARE.md`](ARQUITETURA_SOFTWARE.md); aqui está só a tradução para cada linguagem.
> **Versões:** use a estável mais recente, conferida na página oficial no dia, e anote no `ARQUITETURA.md` do projeto. A coluna "validado no kit" diz o que compilou nesta máquina em dez/2026.

---

## 1. Escolha

Ordem de evidências: `Linguagem:`/`AJUSTES` → descrição → projeto no destino → código das fontes (quando for ponto de partida) → padrão **Kotlin**. Detalhes em [`PROMPT_SOFTWARE.md` §1.3](../PROMPT_SOFTWARE.md#13-linguagem).

| Sinal | Linguagem |
|---|---|
| `go.mod`, `*.go` | Go |
| `*.c`, `*.h`, `CMakeLists.txt` sem C++ | C |
| `Cargo.toml`, `*.rs` | Rust |
| `org.jetbrains.kotlin.multiplatform` (ou `kotlin("multiplatform")`) com `org.jetbrains.compose` | CMP |
| `org.jetbrains.kotlin.multiplatform` sem Compose | KMP |
| `build.gradle(.kts)` / `pom.xml` com `kotlin("jvm")` ou `org.jetbrains.kotlin.jvm`; `*.kt` | Kotlin |
| `build.gradle(.kts)` / `pom.xml` sem Kotlin; `*.java` | Java |

Quando a escolha é livre, o que cada uma ensina de diferente num lab de algoritmo:

| Linguagem | Bom para ver | Cuidado |
|---|---|---|
| Go | custo real de alocação (`-benchmem`), *slices* de índices, concorrência simples (`goroutines`, `-race`) | sem genéricos com métodos parametrizados; *benchmark* com `b.Loop()` |
| Java | o algoritmo "como no livro", arrays primitivos, JIT (aquecimento muda tudo) | *boxing* em coleções genéricas distorce medidas |
| Kotlin | mesma JVM com código mais curto; `IntArray`, `value class`, funções `inline` (o `Tracer` desligado não aloca) | `List<Int>` é *boxed*; prefira `IntArray` no núcleo |
| KMP | o **mesmo** algoritmo compilado para JVM, Android, iOS (Native) e Wasm: determinismo entre plataformas e custo de cada *runtime* (JIT × AOT × Wasm) | só a biblioteca padrão comum: nada de `java.*` (`String.format`, `System.nanoTime`, `PrintStream`); `Long`/`ULong` em Wasm e Native custam diferente da JVM |
| CMP | o KMP com uma tela Compose comum: ver o algoritmo andar (tabuleiro, matriz, grafo), jogos e apps de estudo nas quatro plataformas | regra fora da tela (no `:core` e no ViewModel); o trabalho pesado sai da thread principal, e na Web só existe uma thread |
| Rust | memória explícita, estruturas ligadas com **índices** em vez de ponteiros (`Vec<usize>`), `--release` × debug | listas ligadas com `Rc<RefCell<…>>` são lentas e verbosas: use arena/índices (é o próprio desenho do DLX do Knuth) |

## 2. O que é igual em todas

- **CLI `lab`**: `lab` lista; `lab <experimento> [--seed N] [--trace] [--trace-limit N] [--no-counters] [-- args]`. Saídas `0` ok, `1` falha, `2` uso, `3` pendente.
- **Instrumentos**: `Counters`, `Tracer`, `Rng` (SplitMix64, mesmos vetores de teste), `Bench`/`measure`, `forAll`, placeholder do passo.
- **Experimento pronto `instrumentos`**: ordena uma permutação por inserção e mostra contadores, *trace* e *benchmark*. Com `--seed 42` e `1000` como argumento, as quatro contam `comparisons 252248`: prova de que o gerador é o mesmo.
- **`Makefile`** com `list`, `run EXP=… ARGS="…"`, `test`, `lint`, `bench`: o README e o GUIA usam esses nomes.
- Pacote/módulo base renomeado pelo `novo_software.sh`: `dev.handson.<algolab>` (JVM, KMP e CMP), `handson/<algolab>` (Go), crate `<algolab>` (Rust). Em C só muda o título.
- **KMP e CMP** repetem tudo isso: o `:core` é o mesmo código dos instrumentos e da CLI, só que em `commonMain`. Os testes de `commonTest` rodam em cada alvo, e o `instrumentos 1000 --seed 42` conta `252248` também em Android, iOS e Wasm.

- **`problemas/juiz.py`** e o alvo `make juiz P=problemas/<pasta>`: juiz local para as soluções de `04_problemas.md` ([§8](#8-versão-de-competição-formato-de-juiz)).

---

## 3. Go

| Item | Escolha |
|---|---|
| Validado no kit | Go 1.25.6 (`go.mod` com `go 1.25`; versões mais novas leem o mesmo módulo). Estável em dez/2026: 1.27.5 |
| Criar | `KIT/scripts/novo_software.sh <destino> go <algolab> "<Algo Lab>"` |
| Testes | `testing` (tabelas de casos, `t.Run`), `go test -race -count=1 ./...` |
| Propriedade | `instrument.ForAll(t, seed, n, gen, prop)`; *fuzzing* nativo (`func FuzzX(f *testing.F)`) num passo bônus |
| Benchmark | `func BenchmarkX(b *testing.B) { for b.Loop() { … } }` + `go test -bench . -benchmem -count=6`; compare com `benchstat` |
| Lint | `gofmt -l .` vazio + `go vet ./...` (`staticcheck`, se instalado) |
| Perfil | `go test -cpuprofile cpu.out -bench …` + `go tool pprof -http=: cpu.out` |
| Placeholder | `return lab.Pending(N)` |
| `guia.py` | `--raiz M=` (caminhos a partir da raiz) · `--cmd 'gofmt -l . \| (! grep .) && go vet ./... && go test -v -count=1 ./...'` · `--contar go` |

```
03_projeto_pratico/
├── go.mod                         ✅ módulo handson/<algolab>
├── Makefile                       ✅ list, run, test (-race), lint, bench
├── testdata/                      ✅ .gitkeep → instâncias do lab
├── cmd/lab/main.go                ✅ chama lab.Main
└── internal/
    ├── lab/                       ✅ Experiment, Registry, Env, Pending, CLI (+ testes)
    ├── instrument/                ✅ Counters, Tracer, Rng, Measure, ForAll (+ testes e um Benchmark modelo)
    ├── experiments/               ✅ registro: "instrumentos" + placeholders
    ├── <nucleo>/                  passo 1…  (ex.: dlx/)
    └── <aplicacao>/               passo N…  (ex.: sudoku/)
```

Idiomas para o núcleo: índices `int32` em *slices* paralelos (`left`, `right`, `up`, `down`, `col`) em vez de *structs* com ponteiros (menos memória, sem GC, cópia trivial para *snapshot*); `Counters`/`Tracer` nil são *no-op*.

## 4. Java

| Item | Escolha |
|---|---|
| Validado no kit | JDK 25 (toolchain; o Gradle baixa via foojay se faltar), Gradle 9.9.3, JUnit 6.1.3 |
| Criar | `KIT/scripts/novo_software.sh <destino> java <algolab> "<Algo Lab>"` |
| Testes | JUnit Jupiter 6 (`@Test`, `@ParameterizedTest` + `@MethodSource` para tabelas) |
| Propriedade | `Check.forAll(seed, n, gen, prop)`; jqwik como ajuste |
| Benchmark | `Bench.measure` na CLI; JMH (plugin `me.champeau.jmh`) com `Ajustes: JMH` |
| Lint | `-Xlint:all -Werror` na compilação (`make lint` = compilar main e testes) |
| Perfil | JFR (`-XX:+FlightRecorder`, `jfr print`) ou async-profiler |
| Placeholder | `throw PendingStepException.pending(N);` |
| Rodar | `./gradlew -q run --args="<exp> --seed 7"` ou `make install` → `build/install/lab/bin/lab` (código de saída real) |
| `guia.py` | `--raiz M=src/main/java/dev/handson/<algolab>/ --raiz T=src/test/java/dev/handson/<algolab>/` · `--cmd './gradlew test -q'` · `--junit 'build/test-results/test/*.xml'` |

```
03_projeto_pratico/
├── settings.gradle.kts · build.gradle.kts · gradle/libs.versions.toml · gradlew   ✅
├── Makefile                                                                         ✅
└── src/
    ├── main/java/dev/handson/<algolab>/
    │   ├── Main.java              ✅
    │   ├── lab/                   ✅ Cli, Experiment, Registry, Env, PendingStepException
    │   ├── instrument/            ✅ Counters, Tracer, Rng, Bench, Check
    │   ├── experiments/           ✅ Experiments.registry(): "instrumentos" + placeholders
    │   └── <nucleo>/              passo 1…
    └── test/
        ├── java/dev/handson/<algolab>/…   ✅ testes de fumaça
        └── resources/                     ✅ .gitkeep → instâncias do lab
```

Idiomas: `int[]` paralelos no núcleo; `record` para valores; `sealed interface` para variantes; evite `List<Integer>` em laço quente. No laço quente, teste `tracer.enabled()` antes de criar a lambda.

## 5. Kotlin

| Item | Escolha |
|---|---|
| Validado no kit | Kotlin 2.5.0 (JVM), JDK 25 (toolchain), Gradle 9.9.3, JUnit 6.1.3 + `kotlin-test` |
| Criar | `KIT/scripts/novo_software.sh <destino> kotlin <algolab> "<Algo Lab>"` |
| Testes | `kotlin.test` (`@Test`, `assertEquals`, `assertFailsWith`) sobre JUnit 6 |
| Propriedade | `forAll(seed, n, gen) { … }`; Kotest property como ajuste |
| Benchmark | `measure(name) { … }` na CLI; kotlinx-benchmark/JMH com `Ajustes: JMH` |
| Lint | `allWarningsAsErrors = true` (`make lint` = compilar main e testes); ktlint/detekt como ajuste |
| Perfil | como Java |
| Placeholder | `fun solve(…): Solution = pending(N)` (`pending` devolve `Nothing`) |
| Rodar | `./gradlew -q run --args="<exp> --seed 7"` ou `make install` |
| `guia.py` | `--raiz M=src/main/kotlin/dev/handson/<algolab>/ --raiz T=src/test/kotlin/dev/handson/<algolab>/` · `--cmd './gradlew test -q'` · `--junit 'build/test-results/test/*.xml'` |

Estrutura igual à do Java com `kotlin/` no lugar de `java/` e `Main.kt`, `Lab.kt` (contrato), `Cli.kt`. Idiomas: `IntArray` no núcleo, `value class` para índices tipados (`NodeId`), `inline` para *hooks* de instrumento, `sealed interface` para variantes, `buildList`/`sequence` só fora do laço quente. Não use `kotlin.random.Random(seed)` nos testes do lab (a sequência não é a das outras linguagens): use o `Rng` do kit.

### 5.1 Kotlin Multiplatform (`kmp`)

| Item | Escolha |
|---|---|
| Validado no kit | Kotlin 2.5.0, AGP 9.5.3 (plugin `com.android.kotlin.multiplatform.library`), Gradle 9.9.3, JDK 21 (toolchain), compileSdk 37.1, Node baixado pelo Gradle (Wasm) |
| Criar | `KIT/scripts/novo_software.sh <destino> kmp <algolab> "<Algo Lab>"` (escreve o `local.properties` com o SDK) |
| Módulos | `:core` (o lab: `lab/`, `instrument/`, `experiments/` em `commonMain`; testes em `commonTest`) · `:cli` (Kotlin/JVM: só o `main` do comando `lab`) |
| Alvos do `:core` | `jvm`, `android` (com `withHostTest`), `iosArm64`, `iosSimulatorArm64`, `wasmJs { nodejs() }` (testes no Node, sem navegador) |
| Testes | `kotlin.test` em `commonTest`. Nome `given…_when…_then…` ou camelCase, **sem crase**: nomes com espaço não compilam no Native nem no Wasm |
| Rodar testes | `make test` (JVM, o ciclo de cada passo) · `make test-all` (`:core:allTests` + `:core:testAndroidHostTest`: os mesmos testes em JVM, Android, iOS e Wasm) |
| Benchmark | `measure(name) { … }` com `TimeSource.Monotonic`; comparar plataformas é um experimento à parte. kotlinx-benchmark (JVM, Native, Wasm) com `Ajustes: kotlinx-benchmark` |
| Lint | `allWarningsAsErrors = true` em todos os alvos (`make lint` compila JVM; `make test-all` compila todos) |
| Placeholder | `fun solve(…): Solution = pending(N)` |
| Rodar | `make run EXP=<exp> ARGS="--seed 7"` ou `make install` → `cli/build/install/lab/bin/lab` |
| `guia.py` | `--raiz M=core/src/commonMain/kotlin/dev/handson/<algolab>/ --raiz T=core/src/commonTest/kotlin/dev/handson/<algolab>/` · `--cmd './gradlew :core:jvmTest -q'` · `--junit 'core/build/test-results/jvmTest/*.xml'` (no último passo, troque por `make test-all` com `--junit 'core/build/test-results/**/*.xml'`: cada teste conta uma vez por alvo). Exporte `ANDROID_HOME`: a cópia do `guia.py` não leva o `local.properties` |

Diferenças para o esqueleto Kotlin (JVM), todas para o código rodar igual em qualquer alvo:

- **Saída:** `Out` (`fun interface`) no lugar do `PrintStream`. A CLI escreve no terminal; testes e telas usam `BufferOut`. `env.out.println(…)` continua igual (é uma extensão).
- **Tempo:** `TimeSource.Monotonic.markNow()` no lugar de `System.nanoTime()`. **Formatação:** `formatNanos` usa aritmética inteira, porque `String.format` só existe na JVM e `Double.toString` muda entre plataformas.
- **Proibido no `commonMain`:** `java.*`, `kotlin.random.Random(seed)` (use o `Rng`), ordem de iteração de `HashMap`/`HashSet` como resultado (ordene), `Double.toString` em saída comparada por teste.
- **Específico de plataforma** (raro num lab de algoritmo): `expect`/`actual` só atrás de uma interface pequena, com teste no *source set* da plataforma (`jvmTest`, `iosSimulatorArm64Test`, `wasmJsTest`, `androidHostTest`).
- **Projeto KMP existente** (ex.: um app com `:core:engine`): o algoritmo vai para o módulo de Kotlin puro e segue a arquitetura documentada do projeto; o `:cli` do kit só entra se o projeto não tiver um ponto de entrada JVM.

### 5.2 Compose Multiplatform (`cmp`)

O `kmp` mais uma interface Compose comum e as cascas de cada plataforma.

| Item | Escolha |
|---|---|
| Validado no kit | o do `kmp` + Compose Multiplatform 1.13.0, Material 3, `androidx.lifecycle` 2.11.1 (ViewModel multiplataforma), Xcode 27 (iOS 18.5+), Chrome (testes Wasm) |
| Criar | `KIT/scripts/novo_software.sh <destino> cmp <algolab> "<Algo Lab>"` (renomeia também o app iOS: `PRODUCT_NAME`, *bundle id* `dev.handson.<algolab>.<AlgoLab>`) |
| Módulos | `:core` e `:cli` (iguais aos do `kmp`) · `:shared` (Compose: `App()`, `LabViewModel`, `LabContent`; framework iOS `Shared`) · `:androidApp`, `:desktopApp`, `:webApp` (Wasm) e `iosApp/` (Xcode): cascas que só chamam `App()` |
| Tela inicial | lista dos experimentos com o status (`pronto`/`passo N`), seed, *trace* e "Rodar". A saída é o mesmo texto da CLI, porque a tela chama `runCli` com um `BufferOut` em `Dispatchers.Default` |
| Padrão | MVVM + MVI: `LabState` imutável, `LabEvent` (`sealed interface`), `LabViewModel.onEvent`. O `LabContent(state, onEvent)` não conhece o ViewModel, e por isso tem *preview* e teste |
| Testes | `commonTest`: ViewModel com `kotlinx-coroutines-test` (`setMain` + `advanceUntilIdle`), em todos os alvos · `jvmTest`: UI com `androidx.compose.ui.test.v2.runComposeUiTest` no Desktop (rápido, sem emulador) |
| Rodar | `make desktop` · `make web` (http://localhost:8080) · `make android` (emulador/aparelho) · `make ios` (abre o Xcode) · `make list`/`run` (CLI) |
| Rodar testes | `make test` (`:core:jvmTest :shared:jvmTest`) · `make test-all` (`allTests` + os dois `testAndroidHostTest`; Wasm do `:shared` no Chrome *headless*) |
| Prints das telas | Roborazzi 1.81.0 no Desktop (`roborazzi-compose-desktop` em `jvmTest`): `make prints` (`:shared:recordRoborazziJvm`) grava em `shared/src/jvmTest/screenshots/`, `make prints-verificar` (`:shared:verifyRoborazziJvm`) compara; o esqueleto não traz prints (o título do lab aparece na tela). Regra do passo de layout: `PROMPT_SOFTWARE.md` §5 |
| `guia.py` | `--raiz M=core/src/commonMain/kotlin/dev/handson/<algolab>/ --raiz U=shared/src/commonMain/kotlin/dev/handson/<algolab>/ui/ --raiz T=core/src/commonTest/kotlin/dev/handson/<algolab>/` · `--cmd './gradlew :core:jvmTest :shared:jvmTest -q'` · `--junit '*/build/test-results/jvmTest/*.xml'` |

**Visualizações:** cada uma nasce no passo do GUIA que a pede, como um *composable* que lê um **estado** exposto pelo `:core`, nunca o texto da saída. Exemplos: a matriz do DLX com as colunas cobertas, o tabuleiro do sudoku, o grafo com a busca. O experimento e a tela usam o mesmo estado, e por isso o teste do `:core` vale para os dois. Animação passo a passo: o algoritmo grava *snapshots* (ou o `Tracer` com eventos estruturados) e a tela os percorre com um controle de passo, sem rodar o algoritmo na thread da UI.

**Plataformas:** o `iosApp` precisa do Xcode e de um simulador; sem Xcode, os alvos iOS ficam de fora do `make test-all`, e o lab diz isso no README. Na Web, só Kotlin/Wasm, sem o alvo `js`: é mais rápido, e build e testes da Web rodam uma vez só.

## 6. Rust

| Item | Escolha |
|---|---|
| Validado no kit | Rust 1.99 (edição 2024, `rust-version = 1.85`). Estável em dez/2026: 1.100.1 |
| Criar | `KIT/scripts/novo_software.sh <destino> rust <algolab> "<Algo Lab>"` |
| Testes | `#[test]` nos módulos (`#[cfg(test)] mod tests`) + `tests/` para a API pública; `cargo test` |
| Propriedade | `instrument::for_all(seed, n, gen, prop)`; `proptest` como ajuste |
| Benchmark | `measure` na CLI, **sempre** `cargo run --release` (`make bench`); `criterion`/`divan` com `Ajustes: criterion` |
| Lint | `cargo fmt --check` + `cargo clippy --all-targets -- -D warnings` (`unsafe_code = "forbid"` no `Cargo.toml`) |
| Perfil | `cargo flamegraph` / `perf` (o perfil `release` já tem `debug = true`) |
| Placeholder | `return pending(N);` (devolve `Err(LabError::Pending(N))`) |
| `guia.py` | `--raiz M=` · `--cmd 'cargo fmt --check && cargo clippy -q --all-targets -- -D warnings && cargo test -q 2>&1'` · `--contar cargo` |

```
03_projeto_pratico/
├── Cargo.toml · rustfmt.toml · Makefile   ✅ crate <algolab>, binário lab
├── tests/
│   ├── smoke.rs                           ✅ instrumentos e CLI pela API pública
│   └── data/                              ✅ .gitkeep → instâncias do lab
└── src/
    ├── main.rs                            ✅ chama lab::run_cli
    ├── lib.rs                             ✅ declara os módulos (o GUIA acrescenta `pub mod <nucleo>;`)
    ├── lab.rs                             ✅ Experiment, Registry, Env, LabError, pending, CLI
    ├── instrument/                        ✅ counters, tracer, rng, bench, check
    ├── experiments.rs                     ✅ registro: "instrumentos" + placeholders
    └── <nucleo>.rs | <nucleo>/            passo 1…
```

Idiomas: estruturas ligadas como **arena de índices** (`Vec<Node>` com `usize`), não `Rc<RefCell<…>>`; `&mut Counters`/`&mut Tracer` por parâmetro; o `Tracer::event` recebe closure (desligado, não formata). Novos módulos exigem `pub mod x;` em `lib.rs`: no GUIA, isso é um `<!-- @@edit src/lib.rs | … @@ -->`.

### 6.1 C

| Item | Escolha |
|---|---|
| Validado no kit | C17; Apple clang 21 (macOS, arm64); gcc 14.2 e clang 19.1 no contêiner Debian trixie |
| Criar | `KIT/scripts/novo_software.sh <destino> c <algolab> "<Algo Lab>"` |
| Build | `Makefile` único: acha todo `.c` de `src/` e `tests/`, compila em paralelo, `build/<variante>` por configuração. O que for só do lab vai em `lab.mk` (opcional, incluído se existir) |
| Testes | `tests/testing.h`: `TEST(nome) { … }` se registra sozinho; `ASSERT`, `ASSERT_INT`, `ASSERT_STR`, `ASSERT_CONTAINS`, `SKIP`. **Um processo por teste**, com limite de tempo: segfault e deadlock viram `--- FAIL` com o motivo. `make test T=<trecho>` |
| Propriedade | `check_for_all(seed, n, prop, stdout)`; `prop` sorteia, confere e descreve o caso |
| Benchmark | `bench_measure` na CLI, sempre com `make bench` (`-O2`) |
| Lint | `-Wall -Wextra -Wpedantic -Wshadow -Werror` + `clang --analyze`; `make fmt` (clang-format) |
| Sanitizers | `make asan` (ASan + UBSan) · `make tsan`. O LeakSanitizer só existe no Linux: `make linux CMD="make -s asan"` |
| Linux | `make linux CMD="…"`: o projeto entra por `tar` num contêiner descartável (funciona fora da `$HOME`) com gcc, clang, gdb, valgrind, strace, ltrace, binutils, cmake, ninja e CMocka. `make linux-shell` para explorar |
| Placeholder | `return lab_pending(env, N);` |
| `guia.py` | `--raiz R=` · `--cmd 'rm -rf build && make -s lint test'` · `--contar go` (a saída imita a do `go test -v`) |

```
03_projeto_pratico/
├── Makefile · .clang-format · docker/Dockerfile   ✅
├── lab.mk                                          (opcional) alvos e variáveis do lab
├── tests/  testing.h · testing.c · test_*.c        ✅ framework + fumaça; um test_<tema>.c por passo
└── src/
    ├── main.c · lab/ · instrument/                 ✅
    ├── experiments/                                ✅ registro + exp_<nome>.c (um arquivo por experimento)
    └── <nucleo>/                                   passo 1…
```

Idiomas: prefixo por módulo (`vec_push`), `const T *` no que só lê, quem aloca documenta quem libera, `_Static_assert` para o que é contrato. Código com defeito que não passa no `-Werror` fica em `exemplos/`, fora do build.

---

## 7. Outras linguagens (sem esqueleto)

C++, Python, TypeScript, Zig, Haskell…: monte o projeto pela mesma forma (CLI `lab` com as mesmas opções e códigos de saída, os cinco instrumentos com o SplitMix64 e os mesmos vetores de teste, `Makefile` com os mesmos alvos), usando o *build*, o *framework* de teste e o *linter* padrão da linguagem. Valide como os outros (build + testes + lint verdes, `instrumentos` com `comparisons 252248` para `--seed 42 1000`). Se ficar bom, copie-o (sem o assunto) para `KIT/esqueleto_software/<linguagem>/`, acrescente o caso em `scripts/novo_software.sh` e uma seção aqui.

---

## 8. Versão de competição (formato de juiz)

Um arquivo, com o nome que o `juiz.py` procura e que os juízes aceitam. **Confira a versão da linguagem no juiz** (página de linguagens do Codeforces, AtCoder, beecrowd, Kattis): ela costuma estar atrás da estável, e recurso novo demais vira erro de compilação lá.

| Linguagem | Arquivo | Leitura rápida | Saída | Cuidados |
|---|---|---|---|---|
| Kotlin (também em labs `kmp`/`cmp`) | `Main.kt` com `fun main()` | `StreamTokenizer(System.in.bufferedReader())` (números) ou `BufferedReader` + `split` | `StringBuilder` + um `print` | `IntArray`, nada de `List<Int>` no laço; recursão profunda → pilha (o juiz local usa `-Xss256m`; no juiz, rode numa `Thread` com pilha grande) |
| Java | `Main.java`, `public class Main` (beecrowd exige o nome) | `DataInputStream` próprio ou `StreamTokenizer` | `StringBuilder`/`PrintWriter` com `flush` | `Scanner` é lento para 10⁵+ números; mesmo cuidado de pilha |
| Go | `main.go`, `package main` | `bufio.NewReaderSize(os.Stdin, 1<<20)` + `fmt.Fscan` (ou leitura manual de bytes para 10⁶+) | `bufio.NewWriter` + `defer Flush()` | numa pasta de `problemas/` do lab, o arquivo entra em `go vet ./...` e `gofmt`: mantenha-o formatado |
| C | `main.c` | `scanf` basta até ~10⁵ números; acima, `getchar_unlocked` ou `fread` do stdin inteiro | `printf` (tem buffer) | vetores grandes são `static`, não na pilha; o juiz local compila com `cc -O2 -std=c17 -lm` |
| Rust | `main.rs` com `fn main()` | ler o stdin inteiro (`read_to_string`) + `split_ascii_whitespace` | `BufWriter` sobre `stdout().lock()` | o juiz local compila com `rustc -O --edition 2021` (como Codeforces/AtCoder); sem crates externas |

Comandos do juiz local (de dentro do projeto): `make juiz P=problemas/<pasta>` ou `python3 problemas/juiz.py testar problemas/<pasta> [--tl 1] [--tolerancia 1e-6] [--caso 03]`; estresse: `python3 problemas/juiz.py estresse problemas/<pasta> --gerador '<cmd> {seed}' --oraculo '<cmd>' [--n 500]`. O gerador e o oráculo podem ser experimentos da CLI do lab (ex.: `go run ../../cmd/lab gerar-sudoku -- {seed}`), que já têm o `Rng` e a força bruta.

