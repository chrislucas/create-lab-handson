<!--
MODELO do GUIA.md (TEMA/03_projeto_pratico/GUIA.md). Substitua tudo entre < >.
Regras:
- Cada passo segue o bloco "Passo N" abaixo, nesta ordem de seções. Seções sem conteúdo real são omitidas
  (ex.: passo sem 💥), nunca preenchidas com texto vazio.
- Cada passo termina com "☑️ Checklist do passo N": itens VERIFICÁVEIS (arquivo criado, teste X verde,
  vi o log Y, medi Z). O "Progresso" do topo tem um checkbox por passo; o usuário marca os dois.
- Todo código vem da solução que compilou (PROMPT, fase 3). Caminho completo de cada arquivo antes do bloco.
- 💥 sempre com o resultado REAL observado (mensagem de teste, log, número + aparelho/API).
- 🔬 marca o que foi executado no emulador/aparelho; "roteiro" marca o que não foi reproduzido.
- Exercícios (✍️) têm dica e a solução em <details>.
- Contagem de testes acumulada no título do passo que fecha um bloco ("(27 verdes)").
-->
# GUIA — <Tema>, passo a passo

> Você vai escrever o código. O guia dá o caminho, o porquê e os trechos de referência.
> **💥 Quebre de propósito**: faça sempre; ver o bug acontecer é o que fixa o conceito.
> **✍️ Exercício**: tente antes de abrir a solução em `<details>`.
> Marque os checkboxes à medida que avança (no Studio/VS Code, edite `[ ]` → `[x]`).

**Convenções**
- Caminhos relativos a `app/src/main/kotlin/dev/handson/<algolab>/` (main) e `app/src/test/kotlin/dev/handson/<algolab>/` (test).
- `📚` aponta para [`../01_teoria.md`](../01_teoria.md); `🎤` para [`../02_perguntas_e_respostas.md`](../02_perguntas_e_respostas.md); arquitetura em [`ARQUITETURA.md`](ARQUITETURA.md).
- 🔬 = verificado em <aparelho/emulador, API>. Números de emulador são só relativos: a **forma** do resultado é o que importa.
- <instrumentos prontos e como observá-los, ex.: "Logcat: filtre por `tag:Journal`">.

## Progresso

- [ ] Passo 0 — Preparação
- [ ] Passo 1 — <título>
- [ ] Passo 2 — <título>
- [ ] …
- [ ] Passo N — Bônus staff

## Sumário

| # | Passo | Conceito principal | Teoria | Perguntas |
|---|---|---|---|---|
| 0 | [Preparação](#passo-0--preparação) | estrutura, instrumentos, build | §1 | — |
| 1 | [<título>](#passo-1--título) | <conceito> | §<x> | Q<y> |
| … | | | | |

---

## Passo 0 — Preparação

🎯 **Objetivo:** abrir, rodar e saber onde cada coisa vai morar.

🛠️ **Faça**
1. Abra `03_projeto_pratico/` no Android Studio (não a pasta do tema) e espere o sync.
2. Rode o app: a Home lista os labs; cada um é um placeholder que diz em que passo nasce.
3. Rode `./gradlew :app:testDebugUnitTest` (<n> testes de fumaça passam).
4. Leia [`ARQUITETURA.md`](ARQUITETURA.md) e a teoria §1.

```
<árvore do esqueleto: ✅ = pronto · "passo N" = onde nasce>
```

- **Pronto (instrumentos):** <lista>.
- **Você escreve (o assunto):** <lista>.

☑️ **Checklist do passo 0**
- [ ] O projeto sincroniza e o app abre na Home.
- [ ] `testDebugUnitTest` verde (<n> testes).
- [ ] Li a ARQUITETURA e a teoria §1.

---

## Passo 1 — <título curto: "<Lab> I: a versão ingênua">

🎯 **Objetivo:** <uma ou duas frases: o que se constrói e o que se vai ver dar errado>.

📚 **Conceito:** <3 a 6 linhas; o essencial para fazer o passo> · Teoria [§<x>](../01_teoria.md#<âncora>).

🛠️ **Implementação**

`feature/<feature>/domain/model/<Arquivo>.kt`:

```kotlin
package dev.handson.<algolab>.feature.<feature>.domain.model
// código que compilou na solução
```

`feature/<feature>/presentation/viewmodel/<Feature>ViewModel.kt`:

```kotlin
// …
```

Troque a entrada em `core/navigation/AppNavigation.kt`:

```kotlin
entry<<Feature>Destination> { <Feature>Route(onBack = back) }
```

✍️ **Exercício:** <o que escrever sozinho>. Dica: <dica>.

<details><summary>Solução</summary>

```kotlin
// …
```

</details>

✅ **Como verificar**
- Teste: `./gradlew :app:testDebugUnitTest --tests '*<Feature>*'` → <n> verdes.
- Na tela: <o que aparece>.
- Ferramenta: <Logcat filtro / Layout Inspector / Perfetto / adb …> mostra <o quê>.

💥 **Quebre de propósito**
1. <mudança exata no código, ex.: troque `update {}` por `value = value.copy(...)`>.
2. Rode <teste/experimento>.
3. Resultado real 🔬: <mensagem de falha, log ou número, com aparelho/API>.
4. Por que: <explicação curta>. Desfaça a mudança.

🎤 **Pergunta de entrevista:** <pergunta> → [Q<n>](../02_perguntas_e_respostas.md#<âncora>).

☑️ **Checklist do passo 1**
- [ ] Criei `<Arquivo1>.kt`, `<Arquivo2>.kt`.
- [ ] `<Teste>` verde (<n> no total).
- [ ] Vi <sintoma> em <ferramenta>.
- [ ] Fiz o 💥 e entendi por que <x>.
- [ ] Sei responder Q<n> em voz alta.

---

<!-- Repita o bloco "Passo N" para cada passo. Padrão de progressão dentro de cada lab:
     I: versão ingênua (a das fontes) → II: o contrato/correção → III: casos de borda e produção → IV: testes.
     Ao fim de cada lab, um passo (ou seção) só de testes automatizados. -->

## Passo N — Bônus nível staff

Variações sem código completo (dica + critério de pronto), ligadas às perguntas [Staff]:

### N.1 <variação: escala, migração, observabilidade, CI>
<o que fazer, o que medir, como saber que terminou> · [Q<n>](../02_perguntas_e_respostas.md#<âncora>)

### N.2 Perguntas para treinar em voz alta
1. <pergunta de design>
2. <pergunta de debugging em produção>
3. <code review / parecer técnico>

☑️ **Checklist do passo N**
- [ ] <variação N.1 feita e medida>
- [ ] Respondi as perguntas de N.2 em voz alta, com os números deste projeto.

---

## Checklist final

<!-- Uma linha por aprendizado observável (não por arquivo): "Vi X acontecer e sei explicar por quê". -->
- [ ] Vi <bug 1> acontecer e corrigi (passo <x>).
- [ ] Medi <comparação> (passo <y>): <resultado esperado>.
- [ ] <n> testes verdes.
- [ ] Consigo contar a história do projeto (problema → medição → causa → correção → validação → números) em 3 minutos.
- [ ] Parei o que o lab ligou e liberei o disco que ele ocupou ([abaixo](#ao-terminar-parar-e-liberar-recursos)).

## Ao terminar: parar e liberar recursos

<!-- Obrigatória em todo lab. Só os comandos do que ESTE lab usa, testados, com o que cada um apaga e
     o que mantém. Três níveis: pausar (volto depois), liberar o disco do lab, apagar tudo.
     Diga quanto ocupa (medido: volume do banco, imagens, build/, AVD) e o que o próximo início refaz. -->

O lab deixa ligado: <processos/VMs: servidor, daemons do Gradle, emulador, VM do colima (N CPUs, N GiB)>. Ocupa disco em: <build/, .gradle/, volume do banco (~N MB depois dos experimentos), imagens Docker, cache de build>.

**1. Pausar** (volto depois, com tudo como está):

```bash
<make down | ./gradlew --stop | adb -s emulator-5554 emu kill>
<docker context use default && colima stop -p <perfil>>   # se o lab usou colima
```

**2. Liberar o disco do lab** (mantém ferramentas e imagens base):

```bash
<make disco>                     # quanto ocupa
<make limpar>                    # o que apaga e o que mantém
<rm -rf build .gradle | rm -rf resultados>   # só o que é deste lab
```

**3. Apagar tudo** (o lab acabou):

```bash
<make limpar && docker context use default && colima delete -p <perfil>>   # o próximo colima start recria do zero
```

Confira no fim: <`docker context show` ≠ perfil do lab; `colima list`; `jps` sem GradleDaemon; `adb devices` vazio>.

> Caches compartilhados com outros projetos (Gradle, Kotlin/Native, Go, imagens Android) e builds de outros labs: `python3 <kit>/scripts/limpar.py --listar` mostra tudo com tamanho e risco, e limpa só o que você escolher.
