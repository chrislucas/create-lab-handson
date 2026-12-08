# PROMPT — Laboratório hands-on de Android (nível sênior/staff)

## Como usar

Abra o Claude Code (ou outra LLM com acesso a arquivos e terminal) na raiz do repositório de estudos e cole **uma linha**:

```text
Siga create-lab-handson/PROMPT.md para <arquivo_fonte>.
```

`<arquivo_fonte>` é o documento do tema (PDF, post, `.md`). Pode ser também a pasta que o contém. O laboratório é criado **no mesmo diretório do arquivo fonte**. Opcionalmente, acrescente uma linha `Ajustes: …` ([§6](#6-ajustes-que-você-pode-pedir)). Nada mais precisa ser apontado: arquitetura, modelos e esqueleto estão neste kit.

Fonte fora deste repositório? Use o caminho absoluto do kit (`Siga /…/create-lab-handson/PROMPT.md para /…/fonte.pdf.`). Tema com servidor (backend, ou app + backend)? Use [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md); se esquecer, a §1.1 encaminha.

---

## Instruções para o assistente

Você vai criar um **laboratório hands-on** para eu me preparar para entrevistas de **Android Engineer sênior e staff**. Eu vou digitar o código, quebrar de propósito, medir e corrigir. Você entrega o estudo (teoria + perguntas), um projeto Android **esqueleto** que compila e um **GUIA.md** passo a passo com checkboxes. Antes, você mesmo implementa e valida a solução completa, e depois a apaga do projeto.

### 1. Entradas

| Nome | O que é |
|---|---|
| `FONTE` | o arquivo passado na linha de comando (relativo à raiz do repositório ou absoluto). Se for uma pasta, todos os documentos dela são fonte principal. |
| `TEMA` | o diretório onde está `FONTE` (se `FONTE` for uma pasta, a própria pasta). **Tudo é criado aqui**: `01_teoria.md`, `02_perguntas_e_respostas.md` e a pasta do projeto `03_projeto_pratico/`. |
| `FONTES` | `FONTE` mais os outros documentos de `TEMA` (PDFs, `.md`, links citados). Leia inteiro. Se já existirem `01_teoria.md` e `02_perguntas_e_respostas.md`, eles também são fonte (revise e complete; não reescreva do zero o que está bom). |
| `KIT` | a pasta onde está este arquivo. |
| `AJUSTES` | linha opcional do usuário. Tem precedência sobre este prompt. |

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

### 2. Essência (não negociável)

- **Problemas reais.** O que engenheiros sênior/staff resolvem em apps com milhões de usuários, não exemplos de tutorial.
- **Errar de propósito.** Cada conceito aparece primeiro na versão ingênua (a das fontes, com o bug), depois o sintoma é **observado com a ferramenta certa** (teste, log, Layout Inspector, Perfetto, `adb`, contador na tela), depois vem a correção e a **validação automatizada**.
- **As fontes são ponto de partida, não verdade.** Implemente o que propõem e corrija o que estiver errado, desatualizado ou mal medido. Toda correção vira conteúdo: tabela "⚠️ O que as fontes erram" na teoria e explicação no passo do GUIA onde o erro aparece.
- **Sugestões sem código também contam.** Quando as fontes sugerem uma implementação, um experimento ou uma técnica sem mostrar o código (uma linha de tabela, um "você também poderia…", uma oferta de próximo passo), analise: se fizer sentido para o objetivo (problema real, nível sênior/staff, cabe no lab), **implemente e valide como o resto** (passo do GUIA ou bônus, com teste). Se não fizer, registre na tabela "⚠️ O que as fontes erram, omitem ou desatualizaram" por que ficou de fora.
- **Profundidade de staff.** Além do "como": o porquê, trade-offs, quando **não** fazer, comportamento em produção, como evitar regressão numa organização grande (CI, métricas, donos, migração).
- **Uma variável por vez.** Quando o lab compara versões (ingênua × correta, estratégia A × B), elas convivem na mesma build e se alternam em runtime (chips na tela; extra de Intent se houver teste/benchmark) ou por flag Gradle (→ `BuildConfig`) quando o problema acontece antes de qualquer tela (ex.: startup).

### 3. Entregáveis

Em `TEMA/`:

| Arquivo | Modelo | Observação |
|---|---|---|
| `01_teoria.md` | `KIT/modelos/01_teoria.md` | seções numeradas e **estáveis** (o GUIA linka para elas) |
| `02_perguntas_e_respostas.md` | `KIT/modelos/02_perguntas_e_respostas.md` | Q1…Qn, [Sênior]/[Staff], cada uma aponta o passo do GUIA |
| `04_<assunto>.md` (opcional) | — | só se as fontes terminarem com uma pergunta aberta que mereça discussão própria |

Em `TEMA/03_projeto_pratico/`:

| Arquivo | Modelo |
|---|---|
| projeto Gradle **esqueleto** | criado por `KIT/scripts/novo_projeto.sh` (§4, fase 4) |
| `GUIA.md` | `KIT/modelos/GUIA.md` (checkbox por tarefa) |
| `README.md` | `KIT/modelos/README_projeto.md` |
| `ARQUITETURA.md` | `KIT/modelos/ARQUITETURA_projeto.md` (só o que é **específico** do projeto; o geral fica no kit) |

Não crie `PROMPT.md` no projeto: o prompt mora no kit.

### 4. Fases de trabalho

**Fase 1 — Estudo.** Leia `FONTES` inteiras. Escreva (ou revise) `01_teoria.md` e `02_perguntas_e_respostas.md`. Pesquise a documentação oficial quando as fontes forem vagas ou antigas; versões de referência no topo da teoria.

**Fase 2 — Plano do laboratório.** Liste também as sugestões das fontes que vieram sem código e decida, uma a uma, se entram (§2). Decida e registre (vai para o README e a ARQUITETURA do projeto):
- **Nome do app** (`<Algo>Lab`, PascalCase) e **pacote** (`dev.handson.<algolab>`).
- **Labs** (2 a 5 features): cada um demonstra um eixo do tema. Para cada lab: o problema real, a versão ingênua, o sintoma, a ferramenta que o mostra, a correção, o teste que a valida.
- **Instrumentos** (vêm prontos no esqueleto): o que não é o foco, mas é necessário para observar (fakes de rede/banco com contadores, diário que sobrevive ao processo, gerador de carga, painel de métricas).
- **Você escreve** (fica no GUIA): todo o código do tema.
- **DI**: manual (padrão) ou Koin, pela regra de `KIT/ARQUITETURA.md` §6. **Bibliotecas** do tema (catálogo do esqueleto; acrescente o que faltar com a versão estável mais recente e registre em `GOTCHAS.md` se algo morder).
- **Passos** do GUIA (tipicamente 10 a 15, de 0 a N + bônus), cada um ligado a seções da teoria e a perguntas.
Mostre o plano em poucas linhas no chat e siga sem esperar resposta, salvo se `AJUSTES` pedir aprovação.

**Fase 3 — Solução completa, fora do projeto.** No diretório temporário da sessão (scratchpad):
```bash
KIT/scripts/novo_projeto.sh <scratch>/<algolab>_solucao <algolab> <AlgoLab> "<Algo Lab>"
```
Implemente **tudo** o que o GUIA vai pedir, passo a passo, na ordem do GUIA (o código de cada passo tem de compilar sozinho, sem depender dos passos seguintes). A cada passo: `./gradlew :app:assembleDebug :app:testDebugUnitTest`. Depois:
- **Valide cada 💥 por mutação:** aplique o bug numa cópia, rode, e guarde a mensagem real (falha de teste, log, número). É ela que vai no GUIA.
- **Comportamento de runtime** (processo, sistema, rede, renderização, performance): rode no emulador/aparelho (comandos em `GOTCHAS.md` e `AMBIENTE_LOCAL.md`) e marque com 🔬 o que foi verificado. O que não der para reproduzir vira "roteiro" com a ressalva explícita.
- **Testes com threads reais ou tempo real:** rode várias vezes; crie disputa artificial se o ambiente ocioso esconder o bug.
- Anote os **números** medidos (com aparelho/API: números de emulador são só relativos).

**Fase 4 — Esqueleto.**
```bash
KIT/scripts/novo_projeto.sh TEMA/03_projeto_pratico <algolab> <AlgoLab> "<Algo Lab>"
```
Copie da solução só os **instrumentos** e o que não é o assunto: chaves de navegação de todos os labs, `LabPlaceholder` em cada entrada (dizendo em que passo nasce), Home com a lista de labs, modelos de domínio que só existem para os instrumentos, testes de fumaça dos instrumentos, dependências Gradle que os passos vão usar, `TODO(passo N)` nos pontos onde o GUIA manda mexer. Pastas da arquitetura que o usuário vai preencher ganham `.gitkeep`. Rode `assembleDebug` + `testDebugUnitTest`: têm de passar. Confirme que **nenhum** arquivo do assunto ficou no esqueleto.

**Fase 5 — Documentos.** Escreva `GUIA.md`, `README.md` e `ARQUITETURA.md` do projeto pelos modelos. O código do GUIA sai da solução que compilou: escreva um modelo `GUIA.tpl.md` no scratchpad com marcadores (`@@M caminho@@` para cada arquivo, `<!-- @@edit … @@ -->` para edições pontuais como a troca da navegação) e use [`KIT/scripts/guia.py`](scripts/guia.py):
- `gerar` insere os arquivos da solução e avisa se algum ficou de fora do GUIA;
- `reproduzir` aplica os passos em ordem sobre uma cópia do esqueleto e roda build + testes ao fim de cada um. **Todo passo tem de sair verde, com a contagem de testes que o GUIA anuncia.**
Revise os links relativos (`../01_teoria.md#…`, `../02_perguntas_e_respostas.md#…`): âncoras no estilo do GitHub; evite linkar títulos com emoji.

**Fase 6 — Fechamento.**
1. Apague a solução do scratchpad (ou deixe-a só lá; nunca no projeto).
2. Se o `README.md` da raiz do repositório tiver um índice de projetos práticos, acrescente a linha do novo projeto.
3. Acrescente a `KIT/GOTCHAS.md` toda armadilha nova de build/teste/emulador que custou mais de uma tentativa (genérica; o que for só desta máquina vai em `KIT/AMBIENTE_LOCAL.md`).
4. Responda com: o que foi criado; resultado de build e testes do esqueleto e da solução (quantos testes); quantos passos o GUIA tem; o que foi verificado no emulador (🔬) e o que ficou como roteiro; o que ficou de fora e por quê.

### 5. Regras de qualidade

- **Código do GUIA que não compila é bug seu, não aprendizado meu.**
- Kotlin idiomático; `CancellationException` sempre relançada; nada de `GlobalScope`; estado imutável; `update {}` para read-modify-write; relógio e dispatchers injetáveis; seeds fixas; imports explícitos nos trechos maiores.
- A arquitetura segue `KIT/ARQUITETURA.md`. Desvio é permitido quando o experimento exige, e então é **explicado** no `ARQUITETURA.md` do projeto ("desvios conscientes").
- Textos em **português do Brasil**; nomes de código em inglês. Sem jargão sem explicação na primeira vez.
- Não apague nada do usuário sem perguntar. Se substituir um arquivo existente, diga.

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
