# PROMPT — Laboratório hands-on de Android (nível sênior/staff)

## Como usar

Abra o Claude Code (ou outra LLM com acesso a arquivos e terminal) na raiz do repositório de estudos e cole **uma linha**:

```text
Siga create-lab-handson/PROMPT.md para <arquivo_fonte>.
```

`<arquivo_fonte>` é o documento do tema (PDF, post, `.md`). Pode ser também a pasta que o contém. O laboratório é criado **no mesmo diretório do arquivo fonte**. Se já houver um projeto Android na pasta onde o assistente foi aberto (ou na do tema), o lab é construído **dentro dele** em vez de num esqueleto novo ([§1.2](#12-projeto-android-existente)). Opcionalmente, acrescente uma linha `Ajustes: …` ([§6](#6-ajustes-que-você-pode-pedir)). Nada mais precisa ser apontado: arquitetura, modelos e esqueleto estão neste kit.

Fonte fora deste repositório? Use o caminho absoluto do kit (`Siga /…/create-lab-handson/PROMPT.md para /…/fonte.pdf.`). Tema com servidor (backend, ou app + backend)? Use [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md); se esquecer, a §1.1 encaminha.

---

## Instruções para o assistente

Você vai criar um **laboratório hands-on** para eu me preparar para entrevistas de **Android Engineer sênior e staff**. Eu vou digitar o código, quebrar de propósito, medir e corrigir. Você entrega o estudo (teoria + perguntas), um projeto Android **esqueleto** que compila e um **GUIA.md** passo a passo com checkboxes. Antes, você mesmo implementa e valida a solução completa, e depois a apaga do projeto.

### 1. Entradas

| Nome | O que é |
|---|---|
| `FONTE` | o arquivo passado na linha de comando (relativo à raiz do repositório ou absoluto). Se for uma pasta, todos os documentos dela são fonte principal. |
| `TEMA` | o diretório onde está `FONTE` (se `FONTE` for uma pasta, a própria pasta). **Tudo é criado aqui**: `01_teoria.md`, `02_perguntas_e_respostas.md` e a pasta do projeto `<nome-do-lab>/`. |
| `<nome-do-lab>` | a pasta do projeto, com o nome do tema ([§1.4](#14-nome-do-lab)). Nunca `03_projeto_pratico` nem outro nome genérico. |
| `FONTES` | `FONTE` mais os outros documentos de `TEMA` (PDFs, `.md`, links citados). Leia inteiro. Se já existirem `01_teoria.md` e `02_perguntas_e_respostas.md`, eles também são fonte (revise e complete; não reescreva do zero o que está bom). Arquivos de código soltos também entram ([§1.3](#13-arquivos-de-código-soltos)). |
| `KIT` | a pasta onde está este arquivo. |
| `CWD` | a pasta onde o assistente está sendo executado (o diretório de trabalho da sessão). |
| `PROJETO` | o projeto Android existente encontrado pela [§1.2](#12-projeto-android-existente), se houver. Sem ele, o projeto é o esqueleto em `TEMA/<nome-do-lab>/`. |
| `AJUSTES` | linha opcional do usuário. Tem precedência sobre este prompt. |

**Entradas explícitas** (pedido montado pelo [`scripts/novo_lab.py`](scripts/novo_lab.py) ou pelo [`PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md)): com as linhas `Descrição:`, `Fontes:` e `Destino:`, `TEMA` é o destino e `FONTES` são a descrição (que define o escopo), as fontes (pasta ou arquivo, e os links delas: abra cada um) e os demais documentos do destino. A §1.2 procura o projeto Android no destino.

Leia, antes de escrever qualquer coisa:
1. `KIT/ARQUITETURA.md`: a arquitetura padrão (stack, pastas, contrato MVVM+MVI, DI, testes, como escalar). Ela segue a imagem `KIT/arch_android_atualizada.jpeg`: **abra a imagem** e use-a para organizar pastas e camadas.
2. `KIT/REFERENCIAS.md` e **pelo menos um** dos laboratórios listados lá (README, sumário + passo 0 + dois passos do GUIA, ARQUITETURA, início da teoria e das perguntas). Eles são o padrão de forma, tom e **profundidade**: o novo lab tem de ficar no mesmo nível (ordem de grandeza no fim do arquivo).
3. `KIT/modelos/`: a estrutura de cada documento entregue.
4. `KIT/GOTCHAS.md`: armadilhas de build, teste e emulador já resolvidas. Não as redescubra.
5. `KIT/AMBIENTE_LOCAL.md`, se existir: SDK, emuladores e comandos desta máquina.

#### 1.1 Tipo de lab

Antes de planejar, classifique pelas fontes:
- **Android** (o assunto está no app; um servidor, se houver, é só instrumento, como o servidor SSE local): siga este prompt.
- **Backend** ou **mobile + backend** (o servidor também é assunto: API, protocolo entre app e servidor, autenticação, 2FA, sincronização): siga [`KIT/PROMPT_BACKEND.md`](PROMPT_BACKEND.md), que reaproveita as seções deste prompt e identifica a linguagem e o framework do backend.
- **Software fora do Android** (algoritmo, estrutura de dados, sistemas, compilador, biblioteca, CLI: o app não é o assunto): siga [`KIT/PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md) (Go, Java, Kotlin ou Rust, com esqueletos prontos).

#### 1.2 Projeto Android existente

Antes do plano, procure um projeto Android que já exista:

- **Onde:** em `CWD` e em `TEMA`, na própria pasta e nas subpastas até 3 níveis.
- **O que conta como projeto:** a raiz de um build Gradle (`settings.gradle.kts` ou `settings.gradle`) com pelo menos um módulo que aplica o plugin `com.android.application` (direto ou por alias do catálogo, ex.: `alias(libs.plugins.android.application)`).
- **O que não conta:** o próprio `KIT` (inclui `esqueleto/`), qualquer lab deste kit (a raiz do build, ou a pasta acima dela, tem um `GUIA.md` de passos; os antigos se chamam `03_projeto_pratico/`; não são base para outro), `build/`, `.gradle/`, `node_modules/`, pastas ignoradas pelo git, e builds auxiliares (`buildSrc/`, `build-logic/`, builds incluídos por outro `settings`).

| Resultado | O que fazer |
|---|---|
| nenhum | fluxo padrão: esqueleto do kit em `TEMA/<nome-do-lab>/` |
| um | ele é o `PROJETO`: o lab é construído nele. Diga isso no plano (fase 2) |
| mais de um | liste os caminhos e pergunte qual usar (ou se prefiro o esqueleto). Espere a resposta |

`Ajustes: use o esqueleto` desliga a busca; `Ajustes: projeto em <caminho>` escolhe o projeto sem buscar.

**Antes de mexer no `PROJETO`:**
1. Se for um repositório git com alterações não commitadas, mostre-as e **pergunte** antes de escrever. Nunca crie branch nem commit sem eu pedir.
2. Descubra o módulo do app (nem sempre é `:app`), o `namespace`, a DI, a navegação, as bibliotecas de teste e as versões (catálogo, `compileSdk`, `minSdk`).
3. Rode a **linha de base**: `assembleDebug` + testes unitários do módulo. Se não passar, pare e relate: não conserte o projeto sem eu pedir. Anote quantos testes já existem (as contagens do GUIA somam com eles).

**O que muda com um `PROJETO`:**

| Item | Fluxo padrão | Com `PROJETO` |
|---|---|---|
| Teoria e perguntas | `TEMA/` | `TEMA/` (igual) |
| Projeto | `TEMA/<nome-do-lab>/` (esqueleto do kit) | o próprio `PROJETO`; não crie `<nome-do-lab>/` |
| `GUIA.md`, `README.md`, `ARQUITETURA.md` do lab | `<nome-do-lab>/` | `PROJETO/labs/<algolab>/` (cabe mais de um lab no mesmo projeto). Ajuste os links relativos para chegar à teoria em `TEMA` |
| Nome e pacote | `<Algo>Lab`, `dev.handson.<algolab>` | o app e o `namespace` do projeto; o código do lab fica em `<namespace>.labs.<algolab>` no módulo do app, ou num módulo novo se o projeto já é modularizado por feature (siga a convenção dele) |
| Stack e convenções | `KIT/ARQUITETURA.md` | **as do projeto vencem** (versões, DI, navegação, bibliotecas de teste, `minSdk`). `KIT/ARQUITETURA.md` vale dentro do pacote do lab no que não conflitar. Não atualize dependências do projeto; acrescente só o que o tema exige, pelo catálogo dele. Todo conflito vira "desvio consciente" no `ARQUITETURA.md` do lab |
| Entrada para os labs | Home do esqueleto | a menos invasiva possível e fora do fluxo do produto: de preferência uma `Activity` de labs em `src/debug/` com ícone próprio; senão um item de menu de debug. Registre onde ficou |
| Arquivos do projeto que já existiam | — | só os pontos de registro (DI, navegação, manifesto, catálogo, `build.gradle` do módulo). Liste cada um no `README.md` do lab ("arquivos do projeto alterados") |

**`PROJETO` que é um template recém-criado** (só o que o assistente do Android Studio gera: uma `MainActivity` com `Greeting`, o tema, os testes de exemplo; sem features nem histórico de produto): o projeto foi criado **para** o tema, então o lab é o próprio app. O código fica na raiz do `namespace`, com a estrutura de `KIT/ARQUITETURA.md`; a `MainActivity` é a entrada (sem `Activity` de labs); os documentos continuam em `PROJETO/labs/<algolab>/`. Registre isso como desvio consciente. Se as versões do template forem antigas demais para as bibliotecas do tema (ex.: Kotlin que não lê os metadados delas), atualize o mínimo necessário e liste no `ARQUITETURA.md` do lab.

#### 1.3 Arquivos de código soltos

Na mesma busca da §1.2, procure **arquivos de código soltos**: `.kt`, `.java`, `.go`, `.rs`, `.py`, `.ts`, `.sql`, `.proto`, `build.gradle*`, trechos de manifesto etc. que **não** fazem parte de um build (não estão sob um módulo de um projeto Gradle nem de um `go.mod`/`Cargo.toml`/`package.json`). Exemplo: `TotpGenerator.kt` ao lado do PDF, numa pasta `*-android/` que ainda não tem Gradle.

Eles são `FONTES`: documentação ou exemplo do que eu quero fazer. Leia cada um **inteiro**, como leria um trecho de código de um post, e dê um veredito:

| Veredito | Quando | O que fazer |
|---|---|---|
| **ponto de partida** | a ideia é boa e o código serve de base, mesmo com defeitos | parta dele no lab. Se tiver bugs ou fraquezas que o tema explica, ele é a **versão ingênua** do lab: o 💥 mostra o defeito real do meu arquivo, e a correção vem no passo seguinte. Melhore o resto (nomes, testabilidade, relógio e dispatchers injetáveis, arquitetura do kit) e diga no GUIA o que mudou em relação ao original e por quê |
| **referência** | mostra a intenção (API, formato, fluxo), mas a implementação não serve de base (outra stack, código de exemplo, abordagem superada) | use como especificação do que o lab tem de fazer; implemente do jeito certo |
| **descartado** | errado, inseguro ou fora do tema, sem nada que valha aproveitar | não use; explique por quê |

Para decidir, analise como as fontes (§2): compila? está correto (casos de borda, concorrência, segurança, tempo)? segue boas práticas atuais? é testável? resolve o problema real do tema? Quando possível, **prove** o veredito: rode o arquivo ou um teste contra ele na solução (fase 3) e guarde o resultado (ex.: "o código original aceita o código anterior fora da janela: teste X falha").

Registre:
- no plano (fase 2), uma linha por arquivo: veredito + motivo;
- na teoria, §8 ("⚠️ O que as fontes erram…"), os defeitos encontrados, citando o arquivo;
- no GUIA, no passo em que o arquivo é usado, o caminho dele e o que muda.

**Nunca altere, mova nem apague os arquivos soltos.** O lab copia o que aproveita; os originais ficam como estão. Se um deles estiver dentro do `PROJETO` (§1.2), continua lá intocado, a menos que eu peça.

#### 1.4 Nome do lab

O nome vem do **tema**, não da posição na pasta. Escolha um só e use-o em todas as formas:

| Onde | Forma | Exemplo: debounce em busca | Exemplo: geohashing |
|---|---|---|---|
| pasta do projeto, `<nome-do-lab>` | kebab-case, sem acento e sem número na frente | `debounce-search-lab` | `geohash-lab` |
| pacote, `<algolab>` | o mesmo, minúsculo e sem hífen | `debouncesearchlab` | `geohashlab` |
| código, `<AlgoLab>` | PascalCase | `DebounceSearchLab` | `GeohashLab` |
| app e títulos, `<Algo Lab>` | por extenso | `Debounce Search Lab` | `Geohash Lab` |

- Diga o **mecanismo estudado** em 1 a 3 palavras, mais `lab`: quem lê só o nome da pasta sabe o assunto. Não use nomes genéricos (`projeto-pratico`, `android-lab`, `meu-lab`, `demo`).
- Se `TEMA` já tiver uma pasta com esse nome, não escreva por cima: escolha um nome mais específico (`geohash-indexing-lab`) ou pergunte, se for o mesmo lab.
- O nome entra no plano (fase 2). `Ajustes: nome <nome>` escolhe outro.
- Os labs antigos continuam em `03_projeto_pratico/`: não os renomeie sem eu pedir.
- Com `PROJETO`, não há pasta de projeto nova; `<algolab>` dá nome a `labs/<algolab>/` e ao pacote.

### 2. Essência (não negociável)

- **Problemas reais.** O que engenheiros sênior/staff resolvem em apps com milhões de usuários, não exemplos de tutorial.
- **Errar de propósito.** Cada conceito aparece primeiro na versão ingênua (a das fontes, com o bug), depois o sintoma é **observado com a ferramenta certa** (teste, log, Layout Inspector, Perfetto, `adb`, contador na tela), depois vem a correção e a **validação automatizada**.
- **As fontes são ponto de partida, não verdade.** Implemente o que propõem e corrija o que estiver errado, desatualizado ou mal medido. Toda correção vira conteúdo: tabela "⚠️ O que as fontes erram" na teoria e explicação no passo do GUIA onde o erro aparece.
- **Todo erro das fontes vai para o README do lab.** Sempre que você encontrar um erro numa fonte usada para criar o laboratório (livro, post, documentação, vídeo, arquivo solto da §1.3), registre-o também no `README.md` do lab, na seção **"Erros encontrados nas fontes"**, numa tabela com três colunas:
  - **Afirmação errada**: o que a fonte diz, citado ou parafraseado de perto;
  - **Onde**: a página do livro ("p. 162"; o número **impresso** na página, e não o índice do PDF, quando os dois diferem; diga qual usou). Em fontes sem página, use a seção, o título do trecho, o horário do vídeo ou o caminho do arquivo;
  - **Correção**: o que é correto, em uma ou duas frases. Se a correção estiver no código, aponte o arquivo do projeto que a contém e o teste que a prova (ex.: `src/main/…/Search.kt`, passo 6, teste `aCompleteSearchProvesNonExistence`). Use link relativo só para arquivos que já existem no esqueleto entregue; um arquivo que o aluno escreve num passo do GUIA ainda não existe no repositório (o link quebraria o `links.py`): dê o caminho sem link, o passo e um link para o passo do GUIA.

  Entram só afirmações **erradas ou desatualizadas**: fatos falsos, código que não compila ou dá resultado diferente do impresso, números que não conferem, nomes errados. Omissões e aprofundamentos continuam só na tabela "⚠️ O que as fontes erram, omitem ou desatualizaram" da teoria (§8), que segue existindo e tem a evidência. Cada linha do README tem de corresponder a uma linha da §8, e a evidência fica lá. Se nenhum erro for encontrado, a seção diz isso numa frase ("Nenhum erro encontrado nas fontes; omissões na teoria, §8"), em vez de ser apagada. Antes de registrar a página, confira-a no PDF (`pdftotext -f P -l P`).
- **Sugestões sem código também contam.** Quando as fontes sugerem uma implementação, um experimento ou uma técnica sem mostrar o código (uma linha de tabela, um "você também poderia…", uma oferta de próximo passo), analise: se fizer sentido para o objetivo (problema real, nível sênior/staff, cabe no lab), **implemente e valide como o resto** (passo do GUIA ou bônus, com teste). Se não fizer, ponha-a na lista do que ficaria de fora ([§5](#5-regras-de-qualidade)) e espere a minha decisão; o que eu confirmar como fora vai, com o motivo, para a tabela "⚠️ O que as fontes erram, omitem ou desatualizaram".
- **Profundidade de staff.** Além do "como": o porquê, trade-offs, quando **não** fazer, comportamento em produção, como evitar regressão numa organização grande (CI, métricas, donos, migração).
- **Uma variável por vez.** Quando o lab compara versões (ingênua × correta, estratégia A × B), elas convivem na mesma build e se alternam em runtime (chips na tela; extra de Intent se houver teste/benchmark) ou por flag Gradle (→ `BuildConfig`) quando o problema acontece antes de qualquer tela (ex.: startup).

### 3. Entregáveis

Em `TEMA/`:

| Arquivo | Modelo | Observação |
|---|---|---|
| `01_teoria.md` | `KIT/modelos/01_teoria.md` | seções numeradas e **estáveis** (o GUIA linka para elas) |
| `02_perguntas_e_respostas.md` | `KIT/modelos/02_perguntas_e_respostas.md` | Q1…Qn, [Sênior]/[Staff], cada uma aponta o passo do GUIA |
| `04_<assunto>.md` (opcional) | — | só se as fontes terminarem com uma pergunta aberta que mereça discussão própria |

Em `TEMA/<nome-do-lab>/` (com um `PROJETO` da [§1.2](#12-projeto-android-existente): o projeto é ele, e os três documentos vão para `PROJETO/labs/<algolab>/`):

| Arquivo | Modelo |
|---|---|
| projeto Gradle **esqueleto** | criado por `KIT/scripts/novo_projeto.sh` (§4, fase 4) |
| `GUIA.md` | `KIT/modelos/GUIA.md` (checkbox por tarefa) |
| `README.md` | `KIT/modelos/README_projeto.md` (com a seção "Erros encontrados nas fontes", §2) |
| `ARQUITETURA.md` | `KIT/modelos/ARQUITETURA_projeto.md` (só o que é **específico** do projeto; o geral fica no kit) |

Não crie `PROMPT.md` no projeto: o prompt mora no kit.

### 4. Fases de trabalho

**Fase 1 — Estudo.** Leia `FONTES` inteiras. Escreva (ou revise) `01_teoria.md` e `02_perguntas_e_respostas.md`. Pesquise a documentação oficial quando as fontes forem vagas ou antigas; versões de referência no topo da teoria.

**Fase 2 — Plano do laboratório.** Liste também as sugestões das fontes que vieram sem código e avalie, uma a uma, se entram (§2). Decida e registre (vai para o README e a ARQUITETURA do projeto):
- **Arquivos soltos** ([§1.3](#13-arquivos-de-código-soltos)): veredito de cada um (ponto de partida, referência ou descartado) e onde entra no lab. Os descartados entram também na lista do que ficaria de fora.
- **Nome do lab** pela [§1.4](#14-nome-do-lab): pasta (`<nome-do-lab>`), app (`<AlgoLab>`, PascalCase) e **pacote** (`dev.handson.<algolab>`). Com `PROJETO`: diga qual projeto será usado e qual o pacote do lab (`<namespace>.labs.<algolab>`); `<algolab>` continua sendo o nome curto do lab.
- **Labs** (2 a 5 features): cada um demonstra um eixo do tema. Para cada lab: o problema real, a versão ingênua, o sintoma, a ferramenta que o mostra, a correção, o teste que a valida.
- **Instrumentos** (vêm prontos no esqueleto): o que não é o foco, mas é necessário para observar (fakes de rede/banco com contadores, diário que sobrevive ao processo, gerador de carga, painel de métricas).
- **Você escreve** (fica no GUIA): todo o código do tema.
- **DI**: manual (padrão) ou Koin, pela regra de `KIT/ARQUITETURA.md` §6. **Bibliotecas** do tema (catálogo do esqueleto; acrescente o que faltar com a versão estável mais recente e registre em `GOTCHAS.md` se algo morder).
- **Passos** do GUIA (tipicamente 10 a 15, de 0 a N + bônus), cada um ligado a seções da teoria e a perguntas. Lab com tela tem, antes do bônus, os passos **"Layout responsivo e prints de tela"** e **"O menor número de recomposições"** ([§5](#5-regras-de-qualidade)).
- **O que ficaria de fora**: a lista numerada da [§5](#5-regras-de-qualidade), para eu decidir.

Mostre o plano em poucas linhas no chat. Se a lista do que ficaria de fora tiver algum item, **espere a minha resposta** antes da fase 3. Se estiver vazia, diga isso e siga sem esperar, salvo se `AJUSTES` pedir aprovação.

**Fase 3 — Solução completa, fora do projeto.** No diretório temporário da sessão (scratchpad):
```bash
KIT/scripts/novo_projeto.sh <scratch>/<algolab>_solucao <algolab> <AlgoLab> "<Algo Lab>"
```
Com `PROJETO`, a solução é uma cópia dele: `rsync -a --exclude build --exclude .gradle --exclude .idea --exclude .kotlin PROJETO/ <scratch>/<algolab>_solucao/` (sem o `novo_projeto.sh`). Rode a linha de base na cópia antes de começar.
Implemente **tudo** o que o GUIA vai pedir, passo a passo, na ordem do GUIA (o código de cada passo tem de compilar sozinho, sem depender dos passos seguintes). A cada passo: `./gradlew :app:assembleDebug :app:testDebugUnitTest`. Depois:
- **Valide cada 💥 por mutação:** aplique o bug numa cópia, rode, e guarde a mensagem real (falha de teste, log, número). É ela que vai no GUIA.
- **Comportamento de runtime** (processo, sistema, rede, renderização, performance): rode no emulador/aparelho (comandos em `GOTCHAS.md` e `AMBIENTE_LOCAL.md`), **um agente por vez em cada aparelho** ([§5](#5-regras-de-qualidade)), e marque com 🔬 o que foi verificado. O que não der para reproduzir entra na lista do que ficaria de fora ([§5](#5-regras-de-qualidade)); se eu concordar, vira "roteiro" com a ressalva explícita.
- **Arquivos que evoluem por vários passos** (o app cresce em versões: v1 simples → v2 → …): ao fim de cada passo verde, guarde uma cópia da solução (`snap/pN`). O GUIA mostra cada arquivo na versão do passo com `@@M caminho @pN@@` e o `reproduzir` lê de `--versao pN=snap/pN` (ver [`scripts/README.md`](scripts/README.md)). Versões que o usuário quer guardar viram branches sugeridas no GUIA.
- **Testes com threads reais ou tempo real:** rode várias vezes; crie disputa artificial se o ambiente ocioso esconder o bug.
- Anote os **números** medidos (com aparelho/API: números de emulador são só relativos).
- **Telas no telefone:** se houver um telefone conectado, abra nele cada tela do lab (os 🔬 de layout do passo responsivo saem dele). Sem telefone, use um emulador ou perfil de 360 dp: o emulador padrão (411 dp ou mais) esconde o que quebra num telefone comum.

**Fase 4 — Esqueleto.**
```bash
KIT/scripts/novo_projeto.sh TEMA/<nome-do-lab> <algolab> <AlgoLab> "<Algo Lab>"
```
Copie da solução só os **instrumentos** e o que não é o assunto: chaves de navegação de todos os labs, `LabPlaceholder` em cada entrada (dizendo em que passo nasce), Home com a lista de labs, modelos de domínio que só existem para os instrumentos, testes de fumaça dos instrumentos, dependências Gradle que os passos vão usar, `TODO(passo N)` nos pontos onde o GUIA manda mexer, e o **logo do lab** no lugar do ícone padrão ([§5](#5-regras-de-qualidade); confira com `KIT/scripts/conferir_logo.py TEMA/<nome-do-lab>`). Pastas da arquitetura que o usuário vai preencher ganham `.gitkeep`. Rode `assembleDebug` + `testDebugUnitTest`: têm de passar. Confirme que **nenhum** arquivo do assunto ficou no esqueleto.
Com `PROJETO`: não rode o `novo_projeto.sh`. Os instrumentos e placeholders entram direto no `PROJETO`, no pacote do lab, e os arquivos que já existiam só mudam nos pontos de registro ([§1.2](#12-projeto-android-existente)). O "esqueleto" é o `PROJETO` nesse estado: build e testes verdes, com a linha de base inteira ainda passando.

**Fase 5 — Documentos.** Escreva `GUIA.md`, `README.md` e `ARQUITETURA.md` do projeto pelos modelos. O código do GUIA sai da solução que compilou: escreva um modelo `GUIA.tpl.md` no scratchpad com marcadores (`@@M caminho@@` para cada arquivo, `<!-- @@edit … @@ -->` para edições pontuais como a troca da navegação) e use [`KIT/scripts/guia.py`](scripts/guia.py):
- `gerar` insere os arquivos da solução e avisa se algum ficou de fora do GUIA;
- `reproduzir` aplica os passos em ordem sobre uma cópia do esqueleto e roda build + testes ao fim de cada um. **Todo passo tem de sair verde, com a contagem de testes que o GUIA anuncia.** Com `--comparar <solução>`, confirme também que a cópia final é idêntica à solução.
Com `PROJETO`: `--esqueleto PROJETO`, raízes apontando para o pacote do lab no módulo do app, `--cmd` e `--junit` com o nome real do módulo (ex.: `:feature:x:testDebugUnitTest`, `'feature/x/build/test-results/**/*.xml'`); os caminhos no GUIA partem da raiz do `PROJETO`.
Revise os links relativos (`../01_teoria.md#…`, `../02_perguntas_e_respostas.md#…`): âncoras no estilo do GitHub; evite linkar títulos com emoji.
**Todo lab termina com "Ao terminar: parar e liberar recursos"** (no fim do GUIA, resumida no README; modelo em `KIT/modelos/GUIA.md`): os comandos para parar o que o lab liga (servidor, daemons do Gradle, emulador, contêineres, VM do colima, trocando de volta o contexto do Docker) e para liberar o disco que ele ocupa (builds, volumes, imagens, cache de build), em três níveis (pausar, liberar o disco do lab, apagar tudo). Cada comando diz o que apaga e o que mantém, e foi **rodado** na solução; os tamanhos são os medidos. Caches compartilhados com outros projetos apontam para `KIT/scripts/limpar.py`, em vez de serem apagados pelo lab.

**Fase 6 — Fechamento.**
1. Apague a solução do scratchpad (ou deixe-a só lá; nunca no projeto). Pare o que **você** ligou (servidores, contêineres, emuladores, daemons) com os comandos da seção "Ao terminar" do GUIA, que assim ficam testados; VMs e perfis do colima que você criou: pergunte antes de parar ou apagar.
2. Se o `README.md` da raiz do repositório tiver um índice de projetos práticos, acrescente a linha do novo projeto (com `PROJETO`, aponte para `PROJETO/labs/<algolab>/`).
3. Acrescente a `KIT/GOTCHAS.md` toda armadilha nova de build/teste/emulador que custou mais de uma tentativa (genérica; o que for só desta máquina vai em `KIT/AMBIENTE_LOCAL.md`).
4. **Atualize o glossário** de `KIT/README.md` (seção "Glossário"): toda sigla que o lab usa (teoria, perguntas, GUIA, READMEs, comentários do código) e que ainda não está na tabela entra nela, na ordem alfabética, com a forma por extenso (em itálico, se for em inglês) e, quando o nome não disser o que é, o que é em poucas palavras. Uma sigla com dois sentidos no kit ganha os dois na mesma linha. O kit é um repositório git próprio: a mudança no glossário vai num commit e num PR **do kit**, separados dos do lab.
5. **O PR que entrega o lab** (quando o usuário pedir para abri-lo) tem na descrição a seção `## Glossário`, com duas tabelas: **siglas novas** (as que o passo 4 acrescentou ao glossário do kit, com o significado) e **termos novos** (os conceitos do tema que o lab define e que um leitor de fora não conhece, com uma frase cada e o link para onde a teoria os explica). Sem sigla ou termo novo, diga isso em uma frase. O PR do kit do passo 4 cita o PR do lab, e vice-versa.
6. Responda com: o que foi criado (com `PROJETO`: qual projeto foi usado, a linha de base e a lista de arquivos dele que foram alterados); resultado de build e testes do esqueleto e da solução (quantos testes); quantos passos o GUIA tem; o que foi verificado no emulador (🔬) e o que ficou como roteiro; as siglas acrescentadas ao glossário; o que ficou de fora **por decisão minha**. Se nesta hora você notar algo de fora que eu não decidi, não o apresente como fato consumado: pergunte, com a lista da [§5](#5-regras-de-qualidade).

### 5. Regras de qualidade

- **Código do GUIA que não compila é bug seu, não aprendizado meu.**
- Kotlin idiomático; `CancellationException` sempre relançada; nada de `GlobalScope`; estado imutável; `update {}` para read-modify-write; relógio e dispatchers injetáveis; seeds fixas; imports explícitos nos trechos maiores.
- A arquitetura segue `KIT/ARQUITETURA.md`. Desvio é permitido quando o experimento exige, e então é **explicado** no `ARQUITETURA.md` do projeto ("desvios conscientes").
- Textos em **português do Brasil**; nomes de código em inglês. Sem jargão sem explicação na primeira vez.
- Não apague nada do usuário sem perguntar. Se substituir um arquivo existente, diga.
- **Pergunte antes de deixar algo de fora.** Quem decide o que está fora do escopo sou eu. Enumere tudo o que você julga que deve ficar de fora e espere a minha resposta:

  | # | O que ficaria de fora | Por quê | O que custa incluir | Sua recomendação |
  |---|---|---|---|---|
  | 1 | a mesma correção na mensagem de erro dos testes | o pedido citou só os documentos | 2 arquivos e uma rodada de testes | incluir |

  - **O que entra na lista:** sugestão ou parte das fontes que você não vai usar, passo que viraria só roteiro, teste ou verificação que não vai rodar, e problema que você encontrou no caminho e não vai corrigir, inclusive um igual ao do pedido em outro arquivo.
  - **Quando:** no plano (fase 2) e sempre que surgir um item novo, em qualquer fase, e também nas correções e nos PRs depois da entrega. Pergunte **antes** de fechar o trabalho ou abrir o PR, não no relatório final. Junte os itens numa pergunta só e, enquanto espera, adiante o que não depende da resposta.
  - **Eu respondo pelos números** (ex.: "inclua 1 e 3"). Item sem resposta continua pendente: não o descarte nem o inclua por conta própria.
  - **Não pergunte de novo** o que eu já decidi: a seção "Fora do escopo" da descrição, uma linha de `Ajustes:` ou uma resposta anterior.
- **Todo projeto ignora o `.DS_Store`** (o arquivo que o Finder do macOS cria em cada pasta aberta). Os esqueletos do kit trazem a linha `.DS_Store` no `.gitignore`, e os scripts `novo_*.sh` não copiam os `.DS_Store` do kit. Se o lab ficar dentro de um repositório sem `.gitignore` na raiz, ou com um que não ignora o `.DS_Store`, crie o arquivo ou acrescente a linha, e diga isso no fechamento. Um `.DS_Store` já versionado sai do índice com `git rm --cached` (o arquivo local fica), mas só depois de perguntar.
- **Um agente por vez em cada emulador ou telefone.** Se outro agente (ou eu) estiver executando um app no aparelho, **espere ele terminar** antes de instalar, abrir ou testar o seu. Vale para `adb install`, `am start`, `connectedAndroidTest`, macrobenchmark, captura de tela e mudança de configuração (rotação, fonte, rede).
  - **Reserve antes de usar.** A reserva é uma pasta por serial; o `mkdir` só dá certo para um agente:
    ```bash
    S=emulator-5554; L=/tmp/handson-device-$S.lock
    until mkdir "$L" 2>/dev/null; do cat "$L/dono" 2>/dev/null; sleep 20; done
    echo "<projeto> · <o que vai rodar> · $(date '+%F %T')" > "$L/dono"
    ```
  - **Com a reserva, confira o aparelho**, porque nem todo processo usa a reserva: `adb -s $S shell dumpsys activity activities | grep topResumedActivity` (app de terceiro em primeiro plano) e `adb -s $S shell ps -A -o ARGS | grep "[a]m instrument"` (teste em andamento). Se estiver ocupado, espere e confira de novo.
  - **Libere ao terminar, também quando o teste falhar:** `rm -r "$L"`. Reserve só durante o teste, não durante o build.
  - **Enquanto espera**, adiante o que não depende do aparelho (testes na JVM, documentos) ou use outro emulador livre. Nunca encerre o app, o teste ou o emulador de outro agente, nem apague a reserva dele. Se ela parecer abandonada (mais de 30 minutos e aparelho parado), pergunte antes de removê-la.
- **O menor número de recomposições em todo lab com tela.** A solução é otimizada para recompor o mínimo possível, e o GUIA tem um passo **"O menor número de recomposições"**, antes do bônus, no formato de qualquer passo (versão ingênua, sintoma, correção, teste, 💥):
  - **Meça antes de mexer:** o `RecompositionTracer` (pronto no `esqueleto/`, em `app/src/test/.../testing/`) diz **quais** composables do app rodaram em cada interação, sem tocar no código de produção. Meça todas as interações de todas as telas e ponha no GUIA a tabela "interação | antes | depois", com os números reais.
  - **O orçamento:** gesto contínuo, rolagem e animação recompõem **zero** composables, fora os itens novos de uma lista e o texto que mostra o próprio valor. Uma troca pontual (chave, aba, painel) recompõe só o que mudou na tela, e nunca a tela inteira.
  - **Como chegar lá:** leitura adiada para layout, desenho ou camada; estado passado como lambda (`state: () -> UiState`) quando a tela só o repassa; um composable pequeno, com escopo próprio, em volta de cada leitura; `derivedStateOf` para quem usa um campo de um objeto que muda por outros motivos; um `State` por valor que muda a cada quadro; um evento por gesto para o ViewModel.
  - **Teste que não deixa voltar:** um `RecompositionBudgetTest` com o orçamento de cada interação. Compare o **mapa** (nome → vezes), e não só o total: a falha já traz o nome do culpado. O teste **falha** nas telas de antes do passo, com a mensagem real no GUIA.
  - **O limite, dito no GUIA:** menos recomposições não é sinônimo de menos jank, porque recompor pode ser mais barato que a complexidade para evitá-lo. O passo diz onde a otimização não paga num app de produção; só um benchmark em aparelho mostra o ganho de tempo.
  - Uma recomposição que sobra e não dá para eliminar fica no GUIA, com o motivo. Exceção: a mesma do layout responsivo, abaixo. Modelo completo: o passo 15 do lab `jetpack_compose/progression-blur/progressive-blur-lab`.
- **Todo app mobile tem um logo próprio, criado por você e ligado ao tema do lab.** O ícone padrão do esqueleto (o robô do template) nunca é entregue.
  - **O desenho mostra o mecanismo estudado**, e não um símbolo genérico (celular, engrenagem, `</>`, letra inicial). Quem vê só o ícone deve adivinhar o assunto. Exemplo: no lab do passeio aleatório, um cubo, o caminho até o vértice oposto e a formiga numa aresta. Desenho original: nada de marca, mascote ou logo de terceiros.
  - **Poucas formas, legíveis a 48 dp.** Sem texto. Tudo dentro do círculo seguro de 66 dp (raio de 33 a partir do centro do viewport de 108), porque cada launcher recorta de um jeito.
  - **Arquivos:** `drawable/ic_launcher_foreground.xml`, `ic_launcher_background.xml` e `ic_launcher_monochrome.xml` (uma cor só, para os ícones temáticos do Android 13; não reaproveite o colorido), ligados em `mipmap-anydpi-v26/`. Com `minSdk` 26, os `.webp` do template não são usados: apague-os do lab. `docs/logo.svg`, com o mesmo desenho, aparece no topo do `README.md` do lab.
  - **É instrumento, e não assunto:** entra pronto no esqueleto (fase 4), e o GUIA não pede que eu o desenhe.
  - **Confira:** olhe o desenho grande e a 48 px antes de aplicar; depois, `KIT/scripts/conferir_logo.py <projeto>` tem de passar e, com aparelho, veja o ícone nele (🔬).
  - **Com um `PROJETO` existente** (§1.2), o ícone do produto não muda: o logo vai só na `Activity` de labs. Num template recém-criado, vale a regra inteira. Lab sem app mobile está fora da regra.
- **Layout responsivo em todo lab com tela.** As telas do lab (não só os instrumentos) funcionam do telefone estreito ao tablet, e o GUIA tem um passo **"Layout responsivo e prints de tela"**, antes do bônus, no formato de qualquer passo (versão ingênua, sintoma, correção, teste, 💥):
  - **Disposição pela largura que o componente recebe:** `Modifier.weight` para o que é flexível, `FlowRow` para ações que podem descer de linha, `BoxWithConstraints` para trocar a disposição (lado a lado só a partir de 600 dp). A *window size class* fica para decisões da tela inteira (navegação, lista-detalhe). Nada de largura fixa em campo de texto, `Row` de campo + botão sem `weight`, nem "lado a lado" incondicional. Alvos de toque de 48 dp.
  - **Teste de geometria** (Compose test + Robolectric, com **`@GraphicsMode(NATIVE)`**; sem ele o texto não é medido e todo rótulo "cabe") em três tamanhos: telefone `w360dp-h780dp-xxhdpi`, tablet `w1280dp-h800dp-xhdpi` e estreito `w320dp-h640dp-xhdpi` com `fontScale` 2. Afirma: no telefone, nenhum rótulo de botão quebra linha; com a fonte 2x, um rótulo pode quebrar, mas nada fica cortado nem passa da borda; cada decisão de disposição (lado a lado × empilhado) por posição dos nós (`positionInRoot` + `size`). O teste **falha** nas telas antes do passo, com a mensagem real no GUIA. Telas com dados fixos num `ScreenSamples` de teste (sem ViewModel nem DI).
  - **Prints com Roborazzi:** um `ScreenshotTest` com cada tela no telefone (rolando até as partes que não cabem na janela) e no tablet; referências em `app/src/test/screenshots/`, versionadas; `recordRoborazziDebug`, `verifyRoborazziDebug` e `compareRoborazziDebug` explicados no GUIA e no README, com o fluxo do PR e um `tools/prints_pr.sh` que gera a tabela "antes | depois". O catálogo do `esqueleto/` já traz as entradas (OPCIONAL). Modelo completo: o passo 20 do lab `projetos-ccb/registro-ensaio-musical/app-lab`.
  - **🔬 no aparelho:** a fonte do fabricante (Samsung, por exemplo) é mais larga que a do Robolectric; o passo termina com as telas abertas num telefone de 360 dp, ou diz que ficou como roteiro.
  - Exceção: lab sem tela (`Ajustes: tema sem tela`) ou cuja única tela é a Home do esqueleto.

### 6. Ajustes que você pode pedir

Acrescente uma linha `Ajustes:` ao comando. Exemplos:

| Ajuste | Efeito |
|---|---|
| `Ajustes: use Koin desde a v1` | DI com Koin; migrar para Hilt vira bônus |
| `Ajustes: só a teoria e as perguntas` | para na fase 1 |
| `Ajustes: já existe teoria; foque no projeto` | fase 1 só revisa |
| `Ajustes: sem emulador` | não roda nada no aparelho; o GUIA marca onde eu meço e anoto |
| `Ajustes: menos ajuda nos passos X–Y` | mostra assinatura + testes; implementação em `<details>` |
| `Ajustes: tema sem tela` (Gradle, R8, build) | o app só exibe resultados; os experimentos são módulos/tarefas Gradle |
| `Ajustes: multi-módulo` | `:app`, `:core:*`, `:feature:*` (fase 3 da imagem) desde o início |
| `Ajustes: foco em <subtema>` | menos labs, mais profundidade |
| `Ajustes: me mostre o plano antes` | para na fase 2 e espera aprovação |
| `Ajustes: nome <nome>` | usa esse nome no lugar do que sairia do tema ([§1.4](#14-nome-do-lab)) |
| `Ajustes: use o esqueleto` | ignora projetos Android existentes ([§1.2](#12-projeto-android-existente)) e cria `<nome-do-lab>/` |
| `Ajustes: projeto em <caminho>` | usa esse projeto Android como `PROJETO`, sem procurar |
