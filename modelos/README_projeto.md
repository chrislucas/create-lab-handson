<!--
MODELO de TEMA/<nome-do-lab>/README.md. Curto: é a porta de entrada.
O progresso (checkboxes) vive no GUIA.md; aqui só o link.
-->
# Projeto prático — <Tema>

<!-- Lab mobile: logo próprio, ligado ao tema (PROMPT.md §5). Sem app, apague a linha. -->
<img src="docs/logo.svg" width="96" alt="Logo: <o que o desenho mostra>">

**<Algo Lab>**: <1 parágrafo: o app, os labs, o que você vai quebrar, medir e corrigir>.

> Leia antes: [`../01_teoria.md`](../01_teoria.md). Treine depois: [`../02_perguntas_e_respostas.md`](../02_perguntas_e_respostas.md). Fontes: <links>.

## O que o app faz (quando você terminar)

1. **Lab <1>.** <o experimento, o que se alterna na tela, o que os instrumentos mostram>.
2. **Lab <2>.** …

## O que você vai aprender

| Conceito | Passo | Teoria |
|---|---|---|
| <conceito> | 1 | §2.1 |
| MVVM + MVI, DI <manual/Koin>, Navigation 3 | <passos> | [`ARQUITETURA.md`](ARQUITETURA.md) |

## Pré-requisitos

- Android Studio com suporte a AGP 9.5, JDK 17+ (o Gradle baixa o toolchain).
- Emulador ou aparelho API 26+ (<recomendado: API x, por quê>).
- <`adb` no PATH, servidor local, etc., se o tema usar>.
- Stack: Kotlin 2.5, Compose BOM 2026.12, Material 3, Navigation 3, <DI>, Coroutines 1.11, Turbine<, extras>.

## Como rodar

1. Abra **esta pasta** no Android Studio e rode a configuração `app`.
2. Testes: `./gradlew :app:testDebugUnitTest` (<n> de fumaça no esqueleto; <m> ao terminar o guia).
3. <outros: instrumentação, benchmark, servidor local>.
4. Siga o [`GUIA.md`](GUIA.md) a partir do passo 0 e marque o progresso lá.

## Ao terminar: parar e liberar recursos

| Quero | Comando |
|---|---|
| pausar (volto depois) | <`./gradlew --stop`; `adb -s emulator-5554 emu kill`; servidor/Docker, se o lab usar> |
| liberar o disco do lab | <`rm -rf build app/build .gradle .kotlin` (~N MB); volume/imagens, se houver> |
| ver o resto da máquina | `python3 <kit>/scripts/limpar.py --listar` |

Detalhes: [GUIA, "Ao terminar"](GUIA.md#ao-terminar-parar-e-liberar-recursos).

## Mapa dos documentos

| Arquivo | Para quê |
|---|---|
| [`GUIA.md`](GUIA.md) | passo a passo com código, verificações, experimentos 💥 e checkboxes |
| [`ARQUITETURA.md`](ARQUITETURA.md) | o que é específico deste projeto; o padrão geral está em [`create-lab-handson/ARQUITETURA.md`](<caminho relativo>/create-lab-handson/ARQUITETURA.md) |

## O que já vem pronto × o que você escreve

| Pronto no esqueleto (instrumentos) | Você escreve (o assunto) |
|---|---|
| <item> | <item> |

## Erros encontrados nas fontes

<!-- Obrigatória (PROMPT.md §2). Só afirmações erradas ou desatualizadas; omissões ficam na teoria, §8, que tem a evidência. Sem erros: uma frase dizendo isso. -->

Páginas: <numeração impressa no livro | índice do PDF>. Evidência de cada linha: [teoria, §8](../01_teoria.md#8-…).

| Afirmação errada | Onde | Correção |
|---|---|---|
| <o que a fonte diz> | <Livro, p. N · seção · arquivo> | <o que é correto> |
| <o que a fonte diz> | <p. N> | no código: `<arquivo>` ([passo K](GUIA.md#<âncora>), teste `<nome>`); link direto só se o arquivo já vem no esqueleto |

## Perguntas de entrevista que este projeto cobre

| Pergunta | Passo |
|---|---|
| Q1 <resumo> · Q2 <resumo> | 1, 2 |
