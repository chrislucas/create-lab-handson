<!--
MODELO de DESTINO/03_projeto_pratico/README.md (ou PROJETO/labs/<algolab>/README.md) para labs de software.
Curto: é a porta de entrada. O progresso (checkboxes) vive no GUIA.md; aqui só o link.
-->
# Projeto prático: <Tema>

**<Algo Lab>**: <1 parágrafo: a biblioteca que você vai escrever, os experimentos da CLI, o que você vai quebrar, medir e comparar>.

> Leia antes: [`../01_teoria.md`](../01_teoria.md). Treine depois: [`../02_perguntas_e_respostas.md`](../02_perguntas_e_respostas.md) (entrevista) e [`../04_problemas.md`](../04_problemas.md) (juízes online, 🟢 → 🔴). Fontes: <links>.

## O que a CLI faz (quando você terminar)

| Experimento | O que mostra | Exemplo |
|---|---|---|
| `<nome>` | <ex.: resolve a matriz do artigo com trace de cada cover/uncover> | `make run EXP=<nome> ARGS="--trace"` |
| `<nome>` | <ex.: tabela de crescimento: nós visitados e tempo por tamanho> | `make bench EXP=<nome>` |

## O que você vai aprender

| Conceito | Passo | Teoria |
|---|---|---|
| <conceito> | 1 | §2.1 |

## Pré-requisitos

- <linguagem e versão> (<como instalar/conferir>); IDE: <IntelliJ / GoLand / RustRover / VS Code>.
- `make` (opcional: os alvos só encurtam os comandos).

## Como rodar

1. Testes: `make test` (<n> de fumaça no esqueleto; <m> ao terminar o guia).
2. Experimentos: `make list`; `make run EXP=<nome> ARGS="--seed 7 --trace"`.
3. Lint: `make lint`. Medição: `make bench EXP=<nome>`.
4. Problemas de juiz: escreva a solução em `problemas/<pasta>/` e rode `make juiz P=problemas/<pasta>` (veja [`../04_problemas.md`](../04_problemas.md)).
5. Siga o [`GUIA.md`](GUIA.md) a partir do passo 0 e marque o progresso lá.

## Ao terminar: parar e liberar recursos

| Quero | Comando |
|---|---|
| pausar (volto depois) | <processos que o lab deixa vivos: daemons do Gradle, servidor, Docker/colima> |
| liberar o disco do lab | <`make limpar`, ou `rm -rf build target .gradle` (~N MB)> |
| ver o resto da máquina | `python3 <kit>/scripts/limpar.py --listar` |

Detalhes: [GUIA, "Ao terminar"](GUIA.md#ao-terminar-parar-e-liberar-recursos).

## Mapa dos documentos

| Arquivo | Para quê |
|---|---|
| [`GUIA.md`](GUIA.md) | passo a passo com código, verificações, experimentos 💥 e checkboxes |
| [`ARQUITETURA.md`](ARQUITETURA.md) | o que é específico deste projeto; o padrão geral está em [`create-lab-handson/software/ARQUITETURA_SOFTWARE.md`](<caminho relativo ou absoluto>) |

## O que já vem pronto × o que você escreve

| Pronto no esqueleto (instrumentos) | Você escreve (o assunto) |
|---|---|
| CLI `lab`, `Counters`, `Tracer`, `Rng`, `Bench`, `forAll`, placeholders | <núcleo, variantes, aplicações, oráculo> |
| `problemas/juiz.py` e os casos de teste de cada problema | as soluções de juiz (versão de competição) |

<!-- Com PROJETO existente (PROMPT_SOFTWARE §1.4): acrescente "Arquivos do projeto alterados" com a lista. -->

## Erros encontrados nas fontes

<!-- Obrigatória (PROMPT.md §2). Só afirmações erradas ou desatualizadas; omissões ficam na teoria, §8, que tem a evidência. Sem erros: uma frase dizendo isso. -->

Páginas: <numeração impressa no livro | índice do PDF>. Evidência de cada linha: [teoria, §8](../01_teoria.md#8-…).

| Afirmação errada | Onde | Correção |
|---|---|---|
| <o que a fonte diz> | <Livro, p. N · seção · arquivo> | <o que é correto> |
| <o que a fonte diz> | <p. N> | no código: `<arquivo>` ([passo K](GUIA.md#<âncora>), teste `<nome>`); link direto só se o arquivo já vem no esqueleto |

## Perguntas que este projeto cobre

| Pergunta | Passo |
|---|---|
| Q1 <resumo> · Q2 <resumo> | 1, 2 |
