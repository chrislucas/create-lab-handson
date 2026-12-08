<!--
MODELO de TEMA/02_perguntas_e_respostas.md.
- 15 a 30 perguntas. Mistura: conceito, armadilha, debugging em produção, design de sistema,
  code review (trecho de código com bugs), migração, observabilidade.
- Etiqueta [Sênior] ou [Staff] em cada uma. Pelo menos 1/3 [Staff].
- Cada pergunta aponta o passo do GUIA que a demonstra (🛠️). Pergunta sem passo é aceitável, mas diga.
- Termina com um simulado (como contar a história do projeto) e uma pergunta-síntese.
-->
# <Tema> — Perguntas e respostas (sênior → staff)

> Leia [`01_teoria.md`](01_teoria.md) antes. Pratique com o [`03_projeto_pratico`](03_projeto_pratico/README.md): cada pergunta indica o passo do GUIA que a demonstra.
> Etiquetas: **[Sênior]** domínio da API e das armadilhas · **[Staff]** design, escala (milhões de usuários), migração, observabilidade, influência na organização.

## Índice

| # | Pergunta | Nível | Passo |
|---|---|---|---|
| 1 | <pergunta curta> | Sênior | 1 |

---

### 1. [Sênior] <pergunta como o entrevistador faria>

**Resposta curta:** <2 a 4 frases: o que você diria nos primeiros 30 segundos>.

**Explicação aprofundada:** <mecanismo, por quê, números do projeto (🔬), link para a teoria §x>.

**Follow-ups prováveis:**
- *<pergunta seguinte>* → <resposta curta>.

**O que diferencia uma resposta staff:** <o que eleva a resposta: trade-off, produção, escala, organização>.

🛠️ GUIA passo <n>.

---

### <n>. [Staff] Code review: o que está errado?

```kotlin
// trecho com 3 a 5 problemas reais do tema
```

**Problemas:** 1. … 2. … **Versão corrigida:** … 🛠️ GUIA passo <n>.

---

## Simulado: conte a história do projeto

Estrutura (3 minutos): **problema** (o que quebrava e para quem) → **medição** (ferramenta, número antes) → **causa** (mecanismo) → **correção** (e alternativas descartadas) → **validação** (teste/benchmark que impede regressão) → **números** (depois) → **o que faria em escala** (métrica de produção, rollout, dono).

<Exemplo preenchido com os números deste projeto.>

**Pergunta-síntese para treinar em voz alta:** *"<cenário de produto que combina os labs>"*
