# Scripts do kit

Sete scripts, um para cada momento da criação e do uso de um lab:

| Script | Quando | O que faz |
|---|---|---|
| [`novo_lab.py`](#novo_labpy) | **início** (você roda) | recebe descrição, fontes e destino; faz o inventário das fontes, monta o pedido e abre o Claude Code com ele |
| [`novo_projeto.sh`](#novo_projetosh) | fases 3 e 4 (Android) | copia `esqueleto/` para um destino e renomeia pacote, app, tema e rótulo |
| [`novo_backend.sh`](#novo_backendsh) | fases 3 e 4 (backend) | copia `esqueleto_backend/<stack>/` para um destino e renomeia o módulo |
| [`novo_software.sh`](#novo_softwaresh) | fases 3 e 4 (software) | copia `esqueleto_software/<linguagem>/` (C, Go, Java, Kotlin, Rust, KMP, CMP), renomeia pacote/módulo/crate/app e põe o `juiz.py` em `problemas/` |
| [`juiz.py`](#juizpy) | fase 3 (assistente) e depois (você) | juiz local de problemas de juízes online: compila, roda os casos com limite de tempo (AC/WA/TLE/RE) e faz teste de estresse contra um oráculo |
| [`limpar.py`](#limparpy) | **depois** de criar ou estudar um lab (você roda) | analisa o que pode ser limpo (disco e memória), mostra tamanho e risco de cada item e limpa só o que você escolher |
| [`guia.py`](#guiapy) | fase 5 | `gerar`: monta o `GUIA.md` a partir de um modelo e da solução; `reproduzir`: aplica os passos do GUIA sobre o esqueleto e compila/testa a cada passo |

Todos rodam a partir de qualquer diretório: os scripts acham o kit pelo próprio caminho. Os exemplos abaixo usam `KIT=/Users/…/medium-android-interview/create-lab-handson`.

**Ajuda:** todo script tem um menu `-h`/`--help` com uso, argumentos, opções, exemplos e códigos de saída. Sai com `0` e não faz mais nada.

| Comando | Mostra |
|---|---|
| `novo_lab.py -h` | os 3 caminhos e as 7 opções |
| `novo_projeto.sh -h` · `novo_backend.sh -h` · `novo_software.sh -h` | argumentos, regras de nome, linguagens/stacks disponíveis, SDK, exemplos |
| `juiz.py -h` · `juiz.py testar -h` · `juiz.py estresse -h` | os dois comandos, a pasta do problema, vereditos e as opções de cada um |
| `guia.py -h` · `guia.py gerar -h` · `guia.py reproduzir -h` | os marcadores do modelo e as opções de cada comando |
| `conferir_logo.py -h` | o que confere e a opção `--modulo` |
| `limpar.py -h` | as opções, as categorias e exemplos |

Os três `.sh` seguem as mesmas regras:
- **Não sobrescrevem nada.** Se o destino existe e tem arquivos, param sem mudar nada.
- Os argumentos são só posicionais. A única opção é `-h`/`--help`, aceita em qualquer posição. Qualquer outro argumento que comece com `-` é `opção desconhecida` (saída `1`), em vez de virar um caminho.
- Se faltar argumento, imprimem a ajuda e saem com `1`.
- Saem com código `1` em qualquer erro.

---

## `novo_lab.py`

O ponto de entrada para criar um lab a partir de **três caminhos**. Confere as entradas, faz o inventário das fontes, monta o pedido para o [`PROMPT_SOFTWARE.md`](../PROMPT_SOFTWARE.md) e abre o Claude Code no destino. Requer Python 3.9+ (só biblioteca padrão); usa `pdfinfo` (poppler) para contar páginas de PDF, se existir.

```text
novo_lab.py <descricao> <fontes> <destino> [--linguagem go|java|kotlin|rust|kmp|cmp] [--tipo auto|software|android|backend]
            [--ajustes TEXTO]... [--plano] [--imprimir | --copiar] [--claude-arg ARG]...
```

### Argumentos

| # | Argumento | Regra | Efeito |
|---|---|---|---|
| 1 | `descricao` | arquivo existente (`.md`, `.txt`…) | o pedido: o que estudar, construir e explorar ([`modelos/DESCRICAO.md`](../modelos/DESCRICAO.md)). Links dentro dele entram no inventário; caminhos locais que existem (absolutos ou com `~`, ex.: um compêndio de problemas) viram "material de apoio" e ganham `--add-dir` |
| 2 | `fontes` | pasta ou arquivo existente | pasta: todos os arquivos, recursivamente (sem ocultos, `build/`, `target/`, `.git/`…). Arquivo: ele; se for texto, os links dele |
| 3 | `destino` | pasta (pode não existir; a pasta-mãe tem de existir); não pode ser um arquivo nem ficar dentro do kit | onde o lab é criado. Se já tiver um build (Gradle, Maven, Go, Cargo, Node, Python) até 2 níveis abaixo, o inventário avisa e o prompt aplica a §1.4 |

### Opções

| Opção | Efeito |
|---|---|
| `--linguagem L` | linha `Linguagem: L` no pedido (`go`, `java`, `kotlin`, `rust`, `kmp`, `cmp`; os dois últimos são Kotlin Multiplatform sem e com Compose). Sem ela, o prompt decide pelas evidências (padrão Kotlin). Se o destino já for um projeto de outra linguagem, o inventário avisa e o prompt pergunta |
| `--tipo T` | `auto` (padrão) e `software` seguem `PROMPT_SOFTWARE.md`, que classifica e encaminha; `android` segue `PROMPT.md`; `backend`, `PROMPT_BACKEND.md` |
| `--ajustes TEXTO` | acrescenta um ajuste (repetível; juntos numa linha `Ajustes: a; b`) |
| `--plano` | acrescenta `me mostre o plano antes`: o assistente para na fase 2 |
| `--imprimir` | só imprime o pedido (nada é criado, o Claude Code não abre) |
| `--copiar` | imprime e copia o pedido (`pbcopy`, `wl-copy` ou `xclip`) para colar em outro assistente |
| `--claude-arg ARG` | argumento extra para o `claude` (repetível; use `=` para valores com hífen: `--claude-arg=--model --claude-arg=opus`) |

Sem `--imprimir`/`--copiar`: cria o destino (`mkdir -p`), imprime o pedido e **substitui o processo** pelo `claude <pedido> --add-dir KIT --add-dir <pasta das fontes> --add-dir <pasta da descrição> [--add-dir <material de apoio>…]` rodando no destino (pastas que já estão dentro do destino não são repetidas). Sem `claude` no PATH, imprime o pedido e sai com `2`.

### Todas as combinações

As opções são independentes, com duas exceções: `--imprimir` e `--copiar` não podem vir juntas, e `--linguagem` só pesa com `--tipo auto`/`software`.

| Opção | Valores | Combina com | Efeito no pedido / na execução |
|---|---|---|---|
| (nenhuma) | | | pedido para `PROMPT_SOFTWARE.md`, sem `Linguagem:` nem `Ajustes:`; abre o Claude Code no destino |
| `--linguagem` | `go` `java` `kotlin` `rust` `kmp` `cmp` | todas | `Linguagem: L`. Com `--tipo android` ou `backend` a linha vai, mas o prompt de lá escolhe a stack pelas regras dele |
| `--tipo` | `auto` (padrão) `software` `android` `backend` | todas | troca o prompt da 1ª linha: `auto`/`software` → `PROMPT_SOFTWARE.md`, `android` → `PROMPT.md`, `backend` → `PROMPT_BACKEND.md` |
| `--ajustes TEXTO` | repetível | todas | `Ajustes: a; b` (na ordem dada) |
| `--plano` | | todas | soma `me mostre o plano antes` ao fim dos `Ajustes:` (cria a linha se não houver `--ajustes`) |
| `--imprimir` | | todas, **menos** `--copiar` | imprime o pedido; não cria o destino; ignora `--claude-arg`; saída `0` |
| `--copiar` | | todas, **menos** `--imprimir` | imprime e copia; não cria o destino; ignora `--claude-arg`; sem `pbcopy`/`wl-copy`/`xclip`: `✘` e saída `2` |
| `--claude-arg ARG` | repetível | todas | passados ao `claude` depois dos `--add-dir`; só valem sem `--imprimir`/`--copiar` |
| `--imprimir --copiar` | | | erro do argparse (`not allowed with`), saída `2` |
| `-h`/`--help` | | ignora o resto | mostra a ajuda, saída `0` |

| Modo | `claude` no PATH? | Resultado | Saída |
|---|---|---|---|
| normal | sim | cria o destino, imprime o pedido e vira o processo `claude` no destino | a do `claude` |
| normal | não | imprime o pedido e `✘ claude não está no PATH` | `2` |
| `--imprimir` | indiferente | só o pedido | `0` |
| `--copiar` | indiferente | pedido + `📋 pedido copiado` | `0` (ou `2` sem copiador) |

Argumento posicional faltando, opção desconhecida ou valor fora das escolhas (`--linguagem python`): erro do argparse com o uso, saída `2`. As validações dos caminhos (tabela [Saída](#saída)) vêm depois e também saem com `2`.

### O inventário

Classifica cada arquivo das fontes pela extensão: **documentos** (`.pdf` com páginas, `.md`, `.txt`, `.html`, `.docx`, `.ipynb`, `.epub`…), **código solto** (`.kt`, `.java`, `.go`, `.rs`, `.py`, `.c`…), **imagens**, **mídia (sem texto)** e **outros**. Extrai os links (`http(s)://…`) dos arquivos de texto e da descrição, sem repetir. Descreve o destino: novo/vazio, pasta com arquivos, ou projeto (`Gradle Kotlin/JVM`, `Gradle Java`, `Gradle Android`, `Go`, `Cargo`…; com vários projetos no mesmo nível, lista os outros). O inventário **lista, não lê**: o assistente lê tudo na fase 1.

### Saída

| Situação | Saída |
|---|---|
| descrição não é arquivo, fontes não existem, destino é arquivo, pasta-mãe do destino não existe, destino dentro do kit | `✘ …` e código `2` |
| `--imprimir` / `--copiar` | o pedido; `0` |
| normal | o pedido e o Claude Code aberto no destino |

### Exemplos

```bash
# Dancing Links num projeto Kotlin/JVM que já existe (as fontes estão dentro dele)
$KIT/scripts/novo_lab.py ~/estudos/dlx/descricao.md ~/gitlab/DancingLinks/docs/sources ~/gitlab/DancingLinks

# Mesmo tema, projeto novo em Rust, parando no plano
$KIT/scripts/novo_lab.py descricao.md fontes/ ~/labs/dlx-rust --linguagem rust --plano

# Fontes = um arquivo com links; só ver o pedido
$KIT/scripts/novo_lab.py descricao.md links.txt ~/labs/kmp --imprimir

# Tema Android pelo mesmo caminho (TEMA = destino)
$KIT/scripts/novo_lab.py descricao.md fontes/ ~/labs/paging --tipo android
```

---

## `novo_projeto.sh`

Cria um projeto Android pronto para compilar, a partir de [`../esqueleto/`](../esqueleto/).

```text
novo_projeto.sh <destino> <pacote> <NomeDoApp> ["Nome exibido"]
```

### Argumentos

| # | Argumento | Obrigatório | Regra | Efeito |
|---|---|---|---|---|
| 1 | `destino` | sim | não existir, ou ser um diretório vazio | onde o projeto é criado (criado com `mkdir -p`) |
| 2 | `pacote` | sim | `^[a-z][a-z0-9]*$`: minúsculo, sem ponto, sem hífen (`meulab`) | vira `dev.handson.<pacote>` em `namespace`, `applicationId` e pastas `kotlin/dev/handson/<pacote>/` (main e test) |
| 3 | `NomeDoApp` | sim | `^[A-Z][A-Za-z0-9]*$`: PascalCase (`MeuLab`) | `MeuLabApp` (classe `Application`), `Theme.MeuLab`, `rootProject.name = "MeuLab"` |
| 4 | `"Nome exibido"` | não | texto livre (use aspas se tiver espaço) | rótulo do app (`app_name`) e textos "Lab Kit". **Padrão: o próprio `NomeDoApp`** |

Não há flags além de `-h`/`--help`: só argumentos posicionais.

### Variáveis de ambiente

O script escreve `local.properties` (`sdk.dir=…`) com o **primeiro** destes caminhos que tiver uma pasta `platforms/`:

1. `$ANDROID_HOME`
2. `$ANDROID_SDK_ROOT`
3. `~/Library/Android/sdk` (padrão do Android Studio no macOS)
4. `~/Android/Sdk` (padrão no Linux)

Se nenhum servir, o projeto é criado mesmo assim. O script avisa `⚠️ SDK não encontrado`, e **não** cria `local.properties`. Crie o arquivo à mão, ou exporte `ANDROID_HOME` e rode o script de novo em outro destino.

### Todas as combinações

| Argumentos | Destino | SDK encontrado? | Resultado | Saída |
|---|---|---|---|---|
| `-h` ou `--help` em qualquer posição | | | imprime a ajuda, nada é criado | `0` |
| outro argumento começando com `-` | | | `opção desconhecida` | `1` |
| menos de 3 | qualquer | qualquer | imprime a ajuda, nada é criado | `1` |
| 3 ou 4, `pacote` inválido | qualquer | qualquer | `pacote deve ser minúsculo, sem pontos` | `1` |
| 3 ou 4, `NomeDoApp` inválido | qualquer | qualquer | `NomeDoApp deve ser PascalCase` | `1` |
| 3 ou 4 válidos | existe e tem arquivos | qualquer | `já existe e não está vazio: nada foi feito` | `1` |
| 3 válidos | não existe **ou** vazio | sim | projeto criado; rótulo = `NomeDoApp` | `0` |
| 4 válidos | não existe **ou** vazio | sim | projeto criado; rótulo = 4º argumento | `0` |
| 3 válidos | não existe **ou** vazio | não | projeto criado sem `local.properties` + aviso | `0` |
| 4 válidos | não existe **ou** vazio | não | idem, com o rótulo do 4º argumento | `0` |
| mais de 4 | | | os excedentes são ignorados | como a linha de 4 |

As validações acontecem nesta ordem: `-h`/opção desconhecida → quantidade → `pacote` → `NomeDoApp` → destino. A mensagem que aparece é a do primeiro erro.

No fim, se ainda restar `labkit`/`LabKit` em `app/` ou `settings.gradle.kts`, o script lista os arquivos. Isso só acontece se você acrescentar arquivos ao `esqueleto/` com extensões que ele não trata: ele renomeia só `.kt`, `.kts`, `.xml` e `.toml`.

### O que é copiado

`esqueleto/` inteiro, exceto `build/`, `.gradle/`, `.idea/`, `.kotlin/` e `local.properties`. `gradlew` recebe `chmod +x`.

### Exemplos

```bash
# Esqueleto do lab, na pasta do tema (fase 4)
$KIT/scripts/novo_projeto.sh jetpack_compose/modifier_labs/modifier-lab modifierlab ModifierLab "Modifier Lab"

# Solução completa, no scratchpad (fase 3): mesmo pacote e nome, outro destino
$KIT/scripts/novo_projeto.sh /tmp/…/modlab/sol modifierlab ModifierLab "Modifier Lab"

# Lado Android de um lab mobile+backend
$KIT/scripts/novo_projeto.sh seguranca/x/x-lab/android xlab XLab "X Lab"

# Sem rótulo: o app aparece como "MeuLab"
$KIT/scripts/novo_projeto.sh /tmp/teste meulab MeuLab

# SDK fora dos caminhos padrão
ANDROID_HOME=/opt/android-sdk $KIT/scripts/novo_projeto.sh /tmp/teste meulab MeuLab
```

Validar: `(cd <destino> && ./gradlew :app:assembleDebug :app:testDebugUnitTest)`.

---

## `conferir_logo.py`

Diz se o app de um lab mobile tem logo próprio ([`PROMPT.md` §5](../PROMPT.md#5-regras-de-qualidade)), e não o ícone padrão do esqueleto. Só lê arquivos.

```bash
conferir_logo.py <projeto>                        # módulo app
conferir_logo.py <projeto> --modulo androidApp    # labs cmp/kmp
```

Confere o desenho colorido e o monocromático, a ligação em `mipmap-anydpi-v26/`, as sobras `.webp` do template e o `docs/logo.svg` no `README.md`. Não julga o desenho: isso é olhar, a 48 px. Saída: `0` tudo certo · `1` falta algo, uma linha por falta · `2` pasta sem o módulo.

## `novo_backend.sh`

Cria um projeto backend a partir de [`../esqueleto_backend/<stack>/`](../esqueleto_backend/).

```text
novo_backend.sh <destino> <stack> <nome>
```

### Argumentos

| # | Argumento | Obrigatório | Regra | Efeito |
|---|---|---|---|---|
| 1 | `destino` | sim | não existir, ou ser um diretório vazio | onde o projeto é criado |
| 2 | `stack` | sim | nome de uma pasta de `esqueleto_backend/` (hoje: `go`) | qual esqueleto copiar |
| 3 | `nome` | sim | `^[a-z][a-z0-9]*$` (`totplab`) | Go: módulo `handson/<nome>` em `go.mod` e nos imports; título "`<nome>` API" |

Não há flags além de `-h`/`--help`, nem variáveis de ambiente.

### Todas as combinações

| Argumentos | `stack` | Destino | Resultado | Saída |
|---|---|---|---|---|
| `-h` ou `--help` em qualquer posição | | | imprime a ajuda | `0` |
| outro argumento começando com `-` | | | `opção desconhecida` | `1` |
| menos de 3 | | | imprime a ajuda | `1` |
| 3, `nome` inválido | qualquer | qualquer | `nome deve ser minúsculo, sem pontos nem hífens` | `1` |
| 3 válidos | sem pasta em `esqueleto_backend/` (ex.: `ktor`) | qualquer | lista as stacks disponíveis e aponta [`backend/STACKS.md`](../backend/STACKS.md) | `1` |
| 3 válidos | existente | existe e tem arquivos | `nada foi feito` | `1` |
| 3 válidos | `go` | não existe ou vazio | copia; renomeia `handson/labkit` → `handson/<nome>` em `*.go`, `go.mod`, `*.yaml`, `*.http` e `Makefile` | `0` |
| 3 válidos | outra pasta que você criou em `esqueleto_backend/` | não existe ou vazio | só copia; diz para renomear conforme `STACKS.md` | `0` |
| mais de 3 | | | os excedentes são ignorados | como a linha de 3 |

Ordem das validações: `-h`/opção desconhecida → quantidade → `nome` → `stack` → destino.

Ao final, se restar `labkit` (sem diferenciar maiúsculas) em algum arquivo, ele é listado.

O que não é copiado: `bin/`, `build/`, `.gradle/`, `node_modules/` e `.venv/`.

### Exemplos

```bash
# Lab só de backend: o projeto é a raiz da pasta do lab
$KIT/scripts/novo_backend.sh /…/my-topt-authenticator/totp-lab go totplab

# Lab mobile+backend: o servidor fica em backend/
$KIT/scripts/novo_backend.sh seguranca/x/x-lab/backend go xlab
```

Validar (Go): `(cd <destino> && gofmt -l . && go vet ./... && go test -race ./...)`.

**Nova stack:** crie a pasta `esqueleto_backend/<stack>/` com o nome provisório `labkit` e acrescente um `case` no script com a renomeação que ela precisa.

---

## `novo_software.sh`

Cria um projeto de lab de software a partir de [`../esqueleto_software/<linguagem>/`](../esqueleto_software/): CLI `lab` de experimentos, instrumentos (`Counters`, `Tracer`, `Rng` SplitMix64, `Bench`, `forAll`) e testes de fumaça, iguais em todas as linguagens ([`software/LINGUAGENS.md`](../software/LINGUAGENS.md)). `kmp` e `cmp` são Kotlin Multiplatform: o mesmo lab em `commonMain`, e no `cmp` também a tela Compose e os apps de cada plataforma.

```text
novo_software.sh <destino> <linguagem> <nome> ["Nome exibido"]
```

### Argumentos

| # | Argumento | Obrigatório | Regra | Efeito |
|---|---|---|---|---|
| 1 | `destino` | sim | não existir, ou ser um diretório vazio | onde o projeto é criado |
| 2 | `linguagem` | sim | pasta de `esqueleto_software/` (`go`, `java`, `kotlin`, `rust`, `kmp`, `cmp`) | qual esqueleto copiar |
| 3 | `nome` | sim | `^[a-z][a-z0-9]*$` (`dlxlab`) | Go: módulo `handson/<nome>`; Java/Kotlin: pacote `dev.handson.<nome>` (pastas `main` e `test` movidas); Rust: crate `<nome>` (`Cargo.toml`, `Cargo.lock` e `<nome>::` no código); KMP/CMP: pacote `dev.handson.<nome>` em todos os módulos (pastas `.../dev/handson/labkit` movidas), *namespaces* e `applicationId` Android, `mainClass` |
| 4 | `"Nome exibido"` | não | texto livre | título da CLI (troca `Lab Kit`). Também o `app_name` Android e o `<title>` da Web (CMP). Java/Kotlin/KMP/CMP: `rootProject.name` = o nome exibido sem espaços nem símbolos (`"DLX Lab"` → `DLXLab`), se começar com maiúscula; senão o `nome` com inicial maiúscula (`Dlxlab`). Padrão do título: esse mesmo nome. CMP: esse nome também vira o app iOS (`PRODUCT_NAME`, *bundle id* `dev.handson.<nome>.<Nome>`) e o pacote do Desktop |

### Todas as combinações

| Argumentos | `linguagem` | Destino | Resultado | Saída |
|---|---|---|---|---|
| `-h` ou `--help` em qualquer posição | | | imprime a ajuda | `0` |
| outro argumento começando com `-` | | | `opção desconhecida` | `1` |
| menos de 3 | | | imprime a ajuda | `1` |
| 3+, `nome` inválido | qualquer | qualquer | `nome deve ser minúsculo, sem pontos nem hífens` | `1` |
| 3+ válidos | sem pasta (ex.: `python`) | qualquer | lista as disponíveis e aponta `software/LINGUAGENS.md` | `1` |
| 3+ válidos | existente | existe e tem arquivos | `nada foi feito` | `1` |
| 3+ válidos | `c`, `go`, `java`, `kotlin`, `rust` | não existe ou vazio | copia e renomeia; imprime o comando de validação | `0` |
| 3+ válidos | `kmp`, `cmp` | não existe ou vazio | copia, renomeia e escreve `local.properties` com o SDK (`$ANDROID_HOME`, `$ANDROID_SDK_ROOT`, `~/Library/Android/sdk` ou `~/Android/Sdk`, o primeiro com `platforms/`); sem SDK, avisa | `0` |
| 3+ válidos | outra pasta que você criou | não existe ou vazio | só copia | `0` |
| mais de 4 | | | os excedentes são ignorados | como a linha de 4 |

Ordem das validações: `-h`/opção desconhecida → quantidade → `nome` → `linguagem` → destino. Só os argumentos 1 a 4 contam; o 4º (`"Nome exibido"`) muda o título e o nome do projeto, e não muda o resultado da tabela.

Não copia `bin/`, `build/`, `.gradle/`, `.kotlin/`, `.idea/`, `target/`, `xcuserdata/`, `local.properties`, `.DS_Store`. Copia [`juiz.py`](#juizpy) para `<destino>/problemas/juiz.py` (o lab não depende do kit para usá-lo; o `Makefile` tem `make juiz P=problemas/<pasta>`). Ao final, lista os arquivos onde restou `labkit`.

### Exemplos

```bash
# Esqueleto do lab (fase 4)
$KIT/scripts/novo_software.sh ~/labs/dlx/dlx-lab kotlin dlxlab "DLX Lab"
# Solução (fase 3), no scratchpad
$KIT/scripts/novo_software.sh <scratch>/dlxlab_solucao kotlin dlxlab "DLX Lab"
# Comparar linguagens: um projeto por linguagem
$KIT/scripts/novo_software.sh ~/labs/dlx/dlx-lab/go go dlxlab "DLX Lab"
$KIT/scripts/novo_software.sh ~/labs/dlx/dlx-lab/rust rust dlxlab "DLX Lab"
# Multiplataforma: o DLX com uma tela que mostra a matriz (Android, iOS, Desktop, Web)
$KIT/scripts/novo_software.sh ~/labs/dlx/dlx-lab cmp dlxlab "DLX Lab"
```

Validar: `make lint test && make list` (Go, Rust), `./gradlew test && ./gradlew -q run` (Java, Kotlin) ou `make test && make list` e, antes de fechar, `make test-all` (KMP, CMP; o CMP também tem `make desktop`, `web`, `android` e `ios`).

---

## `juiz.py`

Juiz local para soluções no formato de juiz online: um arquivo, lê stdin, escreve stdout. Usado pelo assistente para validar os problemas resolvidos de `04_problemas.md` e por você para testar as suas soluções antes de enviar. Requer Python 3.9+ (só biblioteca padrão) e o compilador da linguagem (`kotlinc`, `javac`, `go`, `rustc`).

```text
juiz.py testar   PASTA [--fonte ARQ] [--tl SEG] [--tolerancia EPS] [--caso NOME]
juiz.py estresse PASTA --gerador 'CMD {seed}' --oraculo 'CMD' [--fonte ARQ] [--n N] [--seed S] [--tl SEG] [--tolerancia EPS]
```

### A pasta do problema

```
problemas/2-cses-1624-chessboard-and-queens/
├── Main.kt          a solução (ou Main.java, main.go, main.rs; com mais de uma, escolha com --fonte)
├── testes/
│   ├── 01.in        entrada
│   ├── 01.out       resposta esperada (sem .out, o caso roda e mostra a saída: veredito ??)
│   └── …
└── .juiz/           binário compilado (no .gitignore dos esqueletos)
```

| Fonte | Compilação | Execução |
|---|---|---|
| `Main.kt` / `main.kt` | `kotlinc … -include-runtime -d .juiz/sol.jar` (~4 s) | `java -Xss256m -jar` |
| `Main.java` | `javac -d .juiz` | `java -Xss256m -cp .juiz Main` |
| `main.go` | `go build -o .juiz/sol` | o binário |
| `main.rs` | `rustc -O --edition 2021` | o binário |
| `main.c` | `cc -O2 -std=c17 … -lm` | o binário |

Recompila só quando a fonte é mais nova que o binário. Erro de compilação: mostra a mensagem e sai com `1`.

### `testar`

Roda cada `testes/*.in` (em ordem alfabética) e compara a saída com o `.out` **por tokens** (espaços e quebras de linha não importam). Uma linha por caso: `✅ AC`, `❌ WA` (o primeiro token diferente), `⏱️ TLE` (passou de `--tl`, padrão 2 s; o processo é morto), `💥 RE` (saída ≠ 0; mostra a linha do `panic`/exceção) ou `❔ ??` (sem `.out`). No fim: `k/n AC · pior tempo`.

| Opção | Efeito |
|---|---|
| `--fonte ARQ` | a solução, se a pasta tiver mais de uma (relativo à pasta ou absoluto) |
| `--tl SEG` | limite por caso (padrão 2). O tempo inclui a partida do processo: na JVM, 0,1–0,3 s a mais que no juiz |
| `--tolerancia EPS` | números iguais se o erro absoluto **ou** relativo ≤ EPS (problemas com ponto flutuante) |
| `--caso NOME` | só esse caso (`--caso 03` roda `03.in`) |

### `estresse`

| Opção | Obrigatória | Padrão | Efeito |
|---|---|---|---|
| `--gerador 'CMD'` | sim | | comando que imprime uma entrada; `{seed}` é trocado pela seed do caso |
| `--oraculo 'CMD'` | sim | | solução de força bruta: lê a entrada no stdin e dá a resposta tida como certa |
| `--n N` | não | `200` | quantos casos |
| `--seed S` | não | `1` | primeira seed (os casos usam `S`, `S+1`, …, `S+N-1`) |
| `--fonte ARQ` | não | a única da pasta | como no `testar` |
| `--tl SEG` | não | `2` | limite da solução por caso; o oráculo tem `10 × SEG` |
| `--tolerancia EPS` | não | comparação exata de tokens | como no `testar` |

Para cada seed de `--seed` (padrão 1) a `--seed + --n - 1` (padrão 200 casos): roda o `--gerador` com `{seed}` substituído (a saída dele é a entrada), roda o `--oraculo` (força bruta, limite 10× `--tl`) e a solução, e compara. Na primeira diferença (ou TLE/RE da solução), salva `testes/estresse-<seed>.in` e `.out` (a resposta do **oráculo**), mostra a entrada e sai com `1`: o caso vira teste de regressão. Gerador ou oráculo com erro: `✘ …` e saída `2`. Os comandos rodam com `shell` na pasta do problema.

### Todas as combinações

| Comando | Opções | Resultado |
|---|---|---|
| `testar PASTA` | | compila se preciso e roda todos os casos, limite 2 s, comparação exata de tokens |
| `testar PASTA` | `--caso NOME` | só `NOME.in` (inexistente: `✘`, saída `2`) |
| `testar PASTA` | `--tl SEG` | outro limite por caso |
| `testar PASTA` | `--tolerancia EPS` | números com erro absoluto ou relativo ≤ EPS contam como iguais; texto continua exato |
| `testar PASTA` | `--fonte ARQ` | obrigatória quando a pasta tem mais de uma solução (sem ela: `✘ mais de uma fonte`, saída `2`) |
| `testar PASTA` | qualquer combinação das quatro | os efeitos se somam (ex.: `--caso 03 --tl 1 --tolerancia 1e-6`) |
| `estresse PASTA` | sem `--gerador` ou sem `--oraculo` | erro do argparse, saída `2` |
| `estresse PASTA` | `--gerador` + `--oraculo` (+ `--n`, `--seed`, `--fonte`, `--tl`, `--tolerancia`, em qualquer combinação) | os efeitos se somam; para no 1º caso diferente |
| `estresse PASTA` | `--caso` | não existe no `estresse` (erro do argparse, saída `2`) |
| qualquer | `-h`/`--help` | ajuda do comando (`juiz.py testar -h`) ou geral (`juiz.py -h`), saída `0` |
| (sem comando) | | erro do argparse com o uso, saída `2` |

### Saída

| Situação | Código |
|---|---|
| todos AC / nenhuma diferença no estresse | `0` |
| algum WA/TLE/RE/??, diferença no estresse ou erro de compilação | `1` |
| pasta, fonte ou casos não encontrados; mais de uma fonte; extensão não suportada; compilador ausente; gerador/oráculo com erro | `2` |

### Exemplos

```bash
# dentro do projeto do lab
make juiz P=problemas/2-cses-1624-chessboard-and-queens
python3 problemas/juiz.py testar problemas/2-cses-1624-chessboard-and-queens --tl 1 --caso 03
# estresse com o gerador e a força bruta da CLI do lab (Go)
python3 problemas/juiz.py estresse problemas/3-x-sudoku --gerador 'go run ../../cmd/lab gerar -- {seed}' \
  --oraculo 'go run ../../cmd/lab forca-bruta' --n 500
```

---

## `guia.py`

Garante duas regras do [`PROMPT.md`](../PROMPT.md):
- O código do GUIA sai da solução que compilou.
- Cada passo compila sozinho, sem depender dos passos seguintes.

Requer Python 3.9 ou mais novo e usa só a biblioteca padrão.

```text
python3 guia.py gerar      MODELO SAIDA --solucao DIR [--raiz L=dir]... [--versao TAG=DIR]...
                           [--cobrir GLOB]... [--ignorar TRECHO]...
python3 guia.py reproduzir MODELO --solucao DIR --esqueleto DIR --cmd 'CMD' [--raiz L=dir]... [--versao TAG=DIR]...
                           [--junit GLOB | --contar go|cargo] [--passos N,M] [--dir-trabalho DIR] [--manter] [--comparar DIR]
python3 guia.py -h | gerar -h | reproduzir -h          (ajuda; saída 0)
```

Sem comando, com opção desconhecida ou sem uma opção obrigatória (`--solucao`, `--esqueleto`, `--cmd`): erro do argparse com o uso, saída `2`.

### O modelo (`GUIA.tpl.md`)

É o GUIA em Markdown com quatro tipos de marcador. Ele fica no scratchpad, junto da solução: não vai para o lab.

| Marcador | Em `gerar` | Em `reproduzir` |
|---|---|---|
| `@@M caminho/Arquivo.kt@@` | troca pelo rótulo `` `caminho/Arquivo.kt`: `` + bloco de código com o arquivo inteiro da solução | copia o arquivo da solução para a cópia do esqueleto |
| `@@T caminho/ArquivoTest.kt@@` | idem, rótulo com "(teste)" | idem |
| `@@<LETRA> caminho@@` (qualquer letra maiúscula) | idem, rótulo sem sufixo | idem |
| `@@M caminho/Arquivo.kt @TAG@@` | idem, lendo o arquivo da **versão** `TAG` (`--versao TAG=DIR`) em vez da solução final | idem, copiando de `DIR` |
| `<!-- @@rm arquivo @@ -->` | **some** do GUIA | apaga o `arquivo` (caminho a partir da raiz do projeto) da cópia; arquivo inexistente gera `⚠️ passo N: @@rm não encontrou …` |
| `<!-- @@edit arquivo \| regex \| substituição @@ -->` | **some** do GUIA (é comentário HTML) | aplica `re.sub(regex, substituição, flags=re.M)` no `arquivo` (caminho a partir da raiz do projeto); a substituição aceita `\1` |
| `## Passo N` (título, no início da linha; o resto do título é livre: `## Passo 4 [backend]: …`) | texto normal | divide o modelo em passos; `N` é o que `--passos` usa e pode ter sufixo de letra (`## Passo 12b`, `--passos 12b`) para inserir um passo sem renumerar os outros. O que vem antes do primeiro passo é ignorado |

- **Caminho real de um marcador:** é o valor de `--raiz LETRA` seguido do caminho escrito no marcador. Exemplo: `--raiz M=app/src/main/kotlin/dev/handson/x/` com `@@M feature/a/A.kt@@` lê `SOL/app/src/main/kotlin/dev/handson/x/feature/a/A.kt`.
- **Linguagem do bloco de código:** vem da extensão:

  | Extensões | Linguagem |
  |---|---|
  | `.kt`, `.kts` | kotlin |
  | `.go` | go |
  | `.py` | python |
  | `.ts` | typescript |
  | `.js` | javascript |
  | `.java` | java |
  | `.sql` | sql |
  | `.yaml`, `.yml` | yaml |
  | `.json` | json |
  | `.toml` | toml |
  | `.xml` | xml |
  | `.proto` | protobuf |
  | `.sh` | bash |
  | `.md` | markdown |
  | `.gradle` | groovy |

  Extensão fora da lista: o bloco sai sem linguagem.
- **Edições:** para o leitor ver a mudança, escreva-a também em texto visível no passo. O marcador `@@edit` só a aplica no `reproduzir`.
- **Versões (`@TAG`):** para labs em que o mesmo arquivo evolui por vários passos (v1 simples → v2 → …). Durante a fase 3, ao fim de cada passo verde, copie a solução para um diretório por passo (ex.: `rsync -a --exclude build --exclude .gradle SOL/ snap/p3/`) e escreva os marcadores com a versão do passo (`@@M core/di/AppContainer.kt @p3@@`). `DIR` tem a mesma estrutura da solução; o destino na cópia é o mesmo caminho. Um arquivo pode aparecer em vários passos, cada vez com uma versão: o GUIA mostra o arquivo inteiro (ponha em `<details>` quando a mudança for pequena e diga em texto o que mudou).
- **Remoções:** o texto do passo deve dizer ao leitor o que apagar; o `@@rm` só aplica no `reproduzir`.
- **Separadores do `@@edit`:** o separador é ` | ` (com espaços). A regex não pode conter ` | `; use `\|` ou uma classe de caracteres.

### `gerar`

| Opção | Obrigatória | Repetível | Significado |
|---|---|---|---|
| `MODELO` | sim | | o `GUIA.tpl.md` |
| `SAIDA` | sim | | arquivo gerado (sobrescrito se existir) |
| `--solucao DIR` | sim | | raiz do projeto com a solução completa |
| `--raiz L=dir` | se o modelo tiver `@@L …@@` | sim, uma por letra | prefixo (relativo a `--solucao`) dos marcadores da letra `L`. `L=` (vazio) = raiz da solução. A barra final é opcional |
| `--cobrir GLOB` | não | sim | arquivos da solução (glob relativo a `--solucao`, `**` recursivo) que **devem** aparecer no GUIA; o script lista os que faltam |
| `--ignorar TRECHO` | não | sim | tira da cobertura os caminhos que contêm `TRECHO` (substring, não glob) |
| `--versao TAG=DIR` | se o modelo tiver `@TAG` | sim, uma por versão | diretório de onde os marcadores `@TAG` leem. Versão sem `--versao`: `versão "TAG" não definida`, saída `1` |

O `gerar` sempre:
- Troca os marcadores.
- Apaga os `@@edit` e os `@@rm`.
- Junta linhas em branco repetidas (sobra dos comentários removidos), só **fora** dos blocos de código: dentro deles fica o espaçamento do arquivo.
- Imprime `SAIDA: N linhas, K arquivos inseridos`.
- Avisa `⚠️ inseridos mais de uma vez` se o mesmo arquivo **na mesma versão** aparece em dois passos. Pela regra do kit, um arquivo nasce em um passo e as mudanças posteriores são `@@edit` ou uma nova versão (`@TAG`).
- A cobertura considera o caminho, qualquer que seja a versão.

**Combinações de `--cobrir`/`--ignorar`:**

| `--cobrir` | `--ignorar` | Efeito |
|---|---|---|
| não | não | só gera |
| sim | não | gera e lista os arquivos dos globs que não estão no GUIA (ou `✅ todos os arquivos…`) |
| sim | sim | idem, desconsiderando os caminhos com os trechos ignorados (ex.: `/home/`, que já vem no esqueleto) |
| não | sim | `--ignorar` não tem efeito (só filtra a cobertura) |

**Erros:**
- Marcador com letra sem `--raiz`: `raiz "M" não definida`, saída `1`.
- Arquivo do marcador inexistente na solução: `FileNotFoundError` do Python, saída `1`.

Fora esses dois casos, a saída é `0`, mesmo com avisos de cobertura ou de duplicata. Leia a saída.

### `reproduzir`

Roteiro:
1. Copia `--esqueleto` para um diretório novo.
2. Para cada `## Passo N`, em ordem:
   1. Copia os arquivos dos marcadores (da solução ou da versão `@TAG`).
   2. Apaga os arquivos dos `@@rm`.
   3. Aplica os `@@edit`.
   4. Roda `--cmd` com `sh` dentro da cópia.
3. Com `--comparar DIR`, compara a cópia final com `DIR` (normalmente a solução) e imprime `✅ a cópia reproduzida é idêntica a DIR` ou as listas `só na cópia`, `só na referência` e `diferentes`. Ignora `build/`, `.gradle/`, `.idea/`, `.kotlin/`, `local.properties` e `.DS_Store`. É a prova de que o GUIA reconstrói a solução **inteira**, não só que cada passo compila.
4. Imprime uma linha por passo: `passo N: exit=X`, com contagem de testes quando há `--junit` ou `--contar`. Abaixo dela vêm até 6 linhas de erro da saída do comando. Contam como erro as linhas que começam com `e: `, `error`, `FAIL`, `--- FAIL`, `panic:`, `E   `, ou que contêm `: error`.

O `stdout` do comando não é mostrado; o diagnóstico vem pelo `exit` e pelas linhas de erro. Um passo que falha não interrompe os seguintes.

Na cópia do esqueleto, nunca entram `.git/`, `build/`, `.gradle/`, `.idea/`, `.kotlin/`, `node_modules/`, `.venv/`, `bin/` nem `target/`. Por isso `--esqueleto` pode ser um projeto Android existente (`PROMPT.md` §1.2): o repositório dele não é copiado nem alterado.

| Opção | Obrigatória | Repetível | Significado |
|---|---|---|---|
| `MODELO` | sim | | o `GUIA.tpl.md` |
| `--solucao DIR` | sim | | de onde vêm os arquivos dos marcadores |
| `--esqueleto DIR` | sim | | o projeto inicial (não é modificado: o script trabalha numa cópia) |
| `--cmd 'CMD'` | sim | | comando de verificação rodado após cada passo, na raiz da cópia (ex.: `./gradlew :app:assembleDebug :app:testDebugUnitTest -q`; `go vet ./... && go test -race ./...`; vários lados com `&&`) |
| `--raiz L=dir` | se o modelo tiver `@@L …@@` | sim | como no `gerar` |
| `--junit GLOB` | não | não | glob (relativo à cópia, `**` recursivo) dos XML JUnit. A cada passo, conta `<testcase>` e falhas (`<failure`/`<error `) e **apaga** os XML lidos, para o passo seguinte contar do zero. Sem ele (e sem `--contar`), só há `exit` |
| `--contar go\|cargo` | não | não | conta os testes pela **saída** do `--cmd`, para linguagens sem JUnit. `go`: linhas `--- PASS`/`--- FAIL` (o `--cmd` precisa de `go test -v`; subtestes contam). `cargo`: soma os `test result: … N passed; M failed` de todos os alvos. Se as duas opções vierem, vale `--junit` |
| `--passos N,M` | não | não | só roda `--cmd` nestes passos. **Os arquivos e edições de todos os passos continuam sendo aplicados**, para o passo N partir do estado certo. Número inexistente: nenhum comando roda e não há aviso |
| `--dir-trabalho DIR` | não | não | diretório (que deve existir) onde criar a cópia `guia_reproduzir_XXXX`. Padrão: o temp do sistema. Use o scratchpad |
| `--manter` | não | não | não apaga a cópia no fim (para abrir no Android Studio, rodar o app ou depurar um passo) |
| `--versao TAG=DIR` | se o modelo tiver `@TAG` | sim | como no `gerar` |
| `--comparar DIR` | não | não | no fim, compara a cópia com `DIR` (ver o roteiro). Diferença conta como problema (saída `1`) |

**Código de saída:**
- `1` se algum passo terminou com `exit ≠ 0`, se algum teste falhou (com `--junit` ou `--contar`), se algum `@@edit` não encontrou a regex, se algum `@@rm` não encontrou o arquivo ou se o `--comparar` achou diferença. A edição não encontrada também gera a linha `⚠️ passo N: edição não encontrou …`.
- `0` se tudo passou.

Por isso o `reproduzir` serve de verificação em script: `guia.py reproduzir … && echo GUIA ok`.

**Todas as combinações das opções opcionais.** `--raiz` e `--versao` são repetíveis e independentes das outras: entram sempre que o modelo usar a letra ou a versão. `--comparar` também é independente: só acrescenta a comparação final (e o código de saída `1` se houver diferença), qualquer que seja a combinação abaixo.

| `--junit` | `--passos` | `--dir-trabalho` | `--manter` | Comportamento |
|---|---|---|---|---|
| – | – | – | – | roda o comando em todos os passos; só `exit`; cópia no temp, apagada no fim |
| – | – | – | ✓ | idem, cópia no temp **mantida** (o caminho aparece na 1ª linha) |
| – | – | ✓ | – | idem ao primeiro, cópia em `DIR`, apagada |
| – | – | ✓ | ✓ | idem, cópia em `DIR` mantida |
| – | ✓ | – | – | aplica todos os passos; comando só nos listados; só `exit` |
| – | ✓ | – | ✓ | idem, cópia mantida no temp: o estado final é o do **último** passo do modelo, não o do último listado |
| – | ✓ | ✓ | – | idem, cópia em `DIR`, apagada |
| – | ✓ | ✓ | ✓ | idem, cópia em `DIR` mantida |
| ✓ | – | – | – | todos os passos com `exit` + `testes=T falhas=F` (compare `T` com o que o GUIA anuncia) |
| ✓ | – | – | ✓ | idem, cópia mantida; os XML do último passo já foram apagados (rode o comando de novo para revê-los) |
| ✓ | – | ✓ | – | idem ao anterior sem manter, cópia em `DIR` |
| ✓ | – | ✓ | ✓ | idem, cópia em `DIR` mantida |
| ✓ | ✓ | – | – | contagem de testes só nos passos listados |
| ✓ | ✓ | – | ✓ | idem, cópia mantida no temp |
| ✓ | ✓ | ✓ | – | idem, cópia em `DIR` |
| ✓ | ✓ | ✓ | ✓ | idem, cópia em `DIR` mantida |

`--contar` se combina com as outras opções exatamente como `--junit` na tabela acima.

Para inspecionar o estado **exato** de um passo intermediário com `--manter`, faça uma cópia do modelo cortada depois de `## Passo N` e reproduza essa cópia.

### Exemplos

```bash
SOL=/tmp/…/modlab/sol           # solução completa (compilada e testada)
ESQ=jetpack_compose/modifier_labs/03_projeto_pratico
R="--raiz M=app/src/main/kotlin/dev/handson/modifierlab/ --raiz T=app/src/test/kotlin/dev/handson/modifierlab/"

# Gerar o GUIA e conferir que todo arquivo de feature da solução aparece nele
python3 $KIT/scripts/guia.py gerar GUIA.tpl.md $ESQ/GUIA.md --solucao $SOL $R \
  --cobrir 'app/src/*/kotlin/**/feature/**/*.kt' --ignorar /home/

# Reproduzir todos os passos com contagem de testes
python3 $KIT/scripts/guia.py reproduzir GUIA.tpl.md --solucao $SOL --esqueleto $ESQ $R \
  --cmd './gradlew :app:assembleDebug :app:testDebugUnitTest -q' \
  --junit 'app/build/test-results/**/*.xml' --dir-trabalho /tmp/…/scratch

# Só conferir os passos 7 e 8, e guardar a cópia para abrir no Studio
python3 $KIT/scripts/guia.py reproduzir GUIA.tpl.md --solucao $SOL --esqueleto $ESQ $R \
  --cmd './gradlew :app:testDebugUnitTest -q' --passos 7,8 --manter

# Lab mobile+backend: uma raiz por lado e um comando que testa os dois
python3 $KIT/scripts/guia.py reproduzir GUIA.tpl.md --solucao $SOL --esqueleto $ESQ \
  --raiz B=backend/ --raiz A=android/app/src/main/kotlin/dev/handson/xlab/ --raiz T=android/app/src/test/kotlin/dev/handson/xlab/ \
  --cmd '(cd backend && go vet ./... && go test -race -count=1 ./...) && (cd android && ./gradlew :app:testDebugUnitTest -q)' \
  --junit 'android/app/build/test-results/**/*.xml'

# Lab de software em Go: caminhos a partir da raiz, testes contados pela saída do go test -v
python3 $KIT/scripts/guia.py reproduzir GUIA.tpl.md --solucao $SOL --esqueleto $ESQ --raiz M= \
  --cmd 'gofmt -l . | (! grep .) && go vet ./... && go test -v -count=1 ./...' --contar go --comparar $SOL

# Lab de software em Rust: módulo novo registrado em lib.rs por @@edit; testes contados pelo cargo
python3 $KIT/scripts/guia.py reproduzir GUIA.tpl.md --solucao $SOL --esqueleto $ESQ --raiz M= \
  --cmd 'cargo fmt --check && cargo clippy -q --all-targets -- -D warnings && cargo test -q' --contar cargo

# Lab de software em Kotlin (JVM, sem Android)
python3 $KIT/scripts/guia.py reproduzir GUIA.tpl.md --solucao $SOL --esqueleto $ESQ \
  --raiz M=src/main/kotlin/dev/handson/dlxlab/ --raiz T=src/test/kotlin/dev/handson/dlxlab/ \
  --cmd './gradlew test -q' --junit 'build/test-results/test/*.xml'
```

**`@@edit` típico** (trocar o placeholder da navegação pela Route do passo):

```markdown
Em `core/navigation/AppNavigation.kt`, troque o placeholder pela Route:

<!-- @@edit app/src/main/kotlin/dev/handson/x/core/navigation/AppNavigation.kt | ^(\s*)entry<Lab1Destination> \{ LabPlaceholder.*$ | \1entry<Lab1Destination> { RaspRoute(onBack = back) } @@ -->
```

**Versões por passo** (lab em que os arquivos evoluem; um snapshot da solução por passo, em `snap/pN`):

```bash
#!/bin/bash   # bash, não zsh: o array monta os --versao
V=(); for i in $(seq 0 11); do V+=(--versao "p$i=$S/snap/p$i"); done
python3 guia.py reproduzir GUIA.tpl.md --solucao $S/sol --esqueleto $S/snap/p0 \
  --raiz M=app/src/main/java/com/x/ --raiz T=app/src/test/java/com/x/ --raiz R= "${V[@]}" \
  --cmd './gradlew :app:assembleDebug :app:testDebugUnitTest -q' --junit 'app/build/test-results/**/*.xml' \
  --dir-trabalho $S/repro --comparar $S/sol
```

No modelo: `@@M core/di/AppContainer.kt @p3@@`, `@@R app/src/main/AndroidManifest.xml @p7@@` (raiz `R=` vazia = raiz do projeto) e `<!-- @@rm app/src/main/java/com/x/core/Provisorio.kt @@ -->`.

---

## `limpar.py`

Criar e estudar labs deixa rastro:
- builds de vários projetos e a solução no scratchpad do Claude Code;
- caches do Gradle, do Kotlin/Native e do Go;
- daemons do Gradle e do Kotlin que ficam vivos depois do build;
- emuladores e VMs.

No macOS, a memória pesa no disco: a **swap** fica no mesmo volume. Quando os processos pedem mais memória do que a RAM tem, os arquivos de swap crescem até encher o disco (um lab inteiro reproduzido pelo `guia.py` sobe vários daemons de 2 a 4 GB cada).

O `limpar.py` analisa tudo isso e mostra uma lista numerada com o tamanho e o risco de cada item. Você escolhe os números e confirma. **Nada é apagado nem encerrado sem confirmação**, e cada ação confere de novo a condição antes de agir (ex.: o daemon continua parado).

Requer Python 3.9 ou mais novo e usa só a biblioteca padrão. Feito para macOS. Em Linux, as partes de disco funcionam; swap, `top` e os caches de `~/Library` ficam de fora.

```text
python3 limpar.py [--listar] [--apenas CATS] [--repo DIR]... [--manter-konan N]
python3 limpar.py -h          (ajuda; saída 0)
```

### Quando rodar

| Momento | Comando |
|---|---|
| Ao terminar de **criar** um lab (o Claude Code já apagou a solução, mas os daemons ficam vivos) | `limpar.py --apenas processos,builds` |
| Ao terminar de **estudar** um lab (você rodou o app e os testes) | `limpar.py --apenas processos,builds` |
| O disco está acabando, ou o Mac está lento e trocando memória | `limpar.py` (tudo) |
| Só para ver, sem risco nenhum | `limpar.py --listar` |

### Opções

| Opção | Efeito |
|---|---|
| (nenhuma) | analisa tudo, mostra a lista e pergunta |
| `--listar` | só analisa e mostra; não pergunta nem muda nada. Também é o comportamento quando a entrada não é um terminal |
| `--apenas CATS` | só as categorias dadas, separadas por vírgula (tabela abaixo) |
| `--repo DIR` | onde procurar builds de labs, versões do Gradle e NDKs referenciados, e `sdk.dir` dos `local.properties`. Repetível. Padrão: a pasta acima do kit (o repositório de estudos) |
| `--manter-konan N` | quantas versões do Kotlin/Native manter, as mais novas. Padrão: 2 |

Categoria desconhecida, `--repo` que não é pasta ou `--manter-konan` menor que 1: erro do argparse, saída `2`.

### O que é analisado

| Categoria | Itens | Risco | Nunca oferece |
|---|---|---|---|
| `builds` | `build/`, `.gradle/`, `.kotlin/` e `target/` dos projetos em `--repo` (um item com a lista por projeto) | seguro | projeto com build rodando agora |
| `claude` | scratchpads de sessões do Claude Code sem alteração há mais de 24 h (`/private/tmp/claude-<uid>/s/*`) | atenção | os alterados nas últimas 24 h (sessão talvez ativa) |
| `gradle` | `build-cache-1`; cache + distribuição de cada versão antiga do Gradle; `transforms` da versão mais nova; logs de daemons encerrados | seguro / atenção se algum projeto usa a versão | `modules-2` (dependências baixadas); versão com daemon rodando |
| `kotlin` | `~/.konan/kotlin-native-prebuilt-*` além das N mais novas | seguro | versão com arquivo aberto por algum processo |
| `go` | `go clean -cache` (seguro); `go clean -modcache` (atenção: baixa de novo) | | |
| `caches` | trivy, Playwright, pip, Homebrew, npm, atualizações baixadas de apps (`*.ShipIt`), caches JetBrains, DerivedData do Xcode, logs do Android Studio/JetBrains, caches e configurações de versões antigas do Android Studio | seguro / atenção | cache de app que está aberto (JetBrains, Xcode) |
| `android` | snapshots Quick Boot de AVDs; imagens de sistema que nenhum AVD usa (em todos os SDKs achados); NDKs antigos que nenhum projeto em `--repo` cita | seguro / atenção | snapshots de emulador ligado; imagem usada por um AVD; o NDK mais novo |
| `ios` | simuladores de runtimes já removidos (`xcrun simctl delete unavailable`) | seguro | |
| `docker` | cache de build (seguro); imagens sem container (atenção) | | **volumes** (dados de bancos) |
| `processos` | daemons do Gradle **parados** (com o último projeto de cada um); daemons do compilador Kotlin; VMs do colima sem containers | seguro / atenção se há build rodando | daemon Gradle compilando; VM com containers; emuladores (só informa) |

Além da lista, o script mostra duas seções:
- **"Não dá para limpar agora"**: o que está em uso e por quê. Ex.: "Transforms do Gradle 9.9.3 (12 GB): há daemons dessa versão rodando". Encerre-os na seção Memória e rode de novo.
- **"Só informação"**: emuladores ligados e apps que usam mais de 1 GB, para você fechar se não estiver usando.

### Como escolher

```text
O que limpar? Números ("1 3 5-7"), "s" = todos os "seguro", Enter = sair: 1 4 19-22
Vai limpar:
    1     3,8 GB  Snapshots (Quick Boot) do AVD Pixel_Tablet_Google_Api
    …
Confirma? [s/N] s
```

- `s` escolhe todos os itens de risco **seguro**. Os de **atenção** só entram pelo número.
- Número inexistente ou texto inválido: o script avisa e pergunta de novo.
- Na confirmação, qualquer coisa diferente de `s`/`sim` cancela sem mudar nada.

No fim, o script mostra o espaço livre e a swap em uso, antes e depois. A swap volta ao disco aos poucos, conforme a pressão de memória cai.

### Garantias

- **Pastas permitidas.** Só apaga dentro da sua pasta pessoal, das pastas `--repo` e da pasta temporária do Claude Code, e nunca a própria raiz. Um link simbólico é apagado como link: o alvo fica.
- **Daemons do Gradle.** O status vem de `gradle --status` da própria versão. Logo antes de encerrar, o script confere de novo se o daemon continua parado; se começou um build, não encerra.
- **Daemons do Kotlin.** Só são "seguro" se nenhum daemon Gradle está compilando, e o script confere de novo antes de encerrar.
- **Como encerra.** Processos recebem SIGTERM (encerramento normal), nunca SIGKILL. O próximo build sobe outro daemon em segundos.

### Saída

`0` tudo certo, nada escolhido ou cancelado · `1` alguma ação falhou (as outras seguem; a falha aparece na linha do item) · `2` argumento inválido.

### Exemplos

```bash
# Só olhar
python3 $KIT/scripts/limpar.py --listar

# Depois de um lab: daemons, VMs e builds dos projetos
python3 $KIT/scripts/limpar.py --apenas processos,builds

# Disco cheio: tudo, com os projetos de trabalho também
python3 $KIT/scripts/limpar.py --repo ~/Documents/medium-android-interview --repo ~/projetos

# Guardar só a versão mais nova do Kotlin/Native
python3 $KIT/scripts/limpar.py --apenas kotlin --manter-konan 1
```
