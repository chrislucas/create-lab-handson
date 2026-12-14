<!--
MODELO de DESTINO/04_problemas.md (labs de algoritmos e estruturas de dados; PROMPT_SOFTWARE.md §3).
Escada de problemas de juízes online, do 🟢 1 ao 🔴 5, ligada aos passos do lab.
Regras:
- NUNCA invente problema: abra cada link, confira título, juiz, ID e que a técnica do lab resolve (ou é o centro
  da solução). Não conferido → não entra. Anote a data da conferência no topo.
- Nível pela evidência do juiz quando houver (rating do Codeforces, dificuldade do AtCoder/kenkoooo, Kattis,
  seção do CSES, Easy/Medium/Hard do LeetCode) e pelo esforço real; diga a evidência na coluna "Dificuldade".
- Enunciado com SUAS palavras, em 1–3 frases. Nunca copie o enunciado. Exemplos de entrada/saída do enunciado
  podem virar casos em testes/, além dos casos próprios.
- "Resolvido" = solução no formato de juiz validada com o juiz local (juiz.py testar e, quando houver oráculo,
  juiz.py estresse), código em <details>. Pelo menos 1 por nível que tiver problema; os outros, só dicas.
- Problema que é de entrevista (LeetCode e afins) leva 🎤; de competição, 🏆.
- Se AMBIENTE_LOCAL.md apontar um compêndio/repositório de problemas, linke os documentos e as provas de lá
  que tratam do tema (seção "Para continuar"), sem copiar.
-->
# <Tema>: problemas de juízes online

> Pratique depois do [`03_projeto_pratico/GUIA.md`](03_projeto_pratico/GUIA.md) (o passo indicado em cada problema é o pré-requisito). Teoria: [`01_teoria.md`](01_teoria.md).
> Links conferidos em <dd/mm/aaaa>. Soluções validadas com o juiz local em <linguagem e versão>.
> **🎤** aparece em entrevistas · **🏆** estilo competição · **✅** resolvido aqui (solução em `<details>`).

## Legenda de dificuldade

| Tag | Nível |
|-----|-------|
| 🟢 | 1: aplicação direta do que o lab construiu |
| 🔵 | 2: um detalhe extra (restrição, formato, contagem em vez de uma solução) |
| 🟡 | 3: modelagem não óbvia ou otimização para passar no limite |
| 🟠 | 4: combinação com outra técnica ou estrutura auxiliar |
| 🔴 | 5: insight forte, várias técnicas, ou o limite exige a melhor implementação |

## Como resolver aqui

1. Crie `03_projeto_pratico/problemas/<pasta do problema>/` com a solução num arquivo só: `Main.kt` / `Main.java` / `main.go` / `main.rs`. Os casos já estão em `testes/` (os do enunciado e outros nossos).
2. Teste: `make juiz P=problemas/<pasta>` (ou `python3 problemas/juiz.py testar problemas/<pasta>`).
3. Quando houver oráculo de força bruta: `python3 problemas/juiz.py estresse problemas/<pasta> --gerador '…{seed}' --oraculo '…'`.
4. Só então envie ao juiz. Anote o veredito e o tempo na tabela de progresso.

## Versão de competição × versão do lab

<O que muda da biblioteca do lab para um arquivo de juiz: sem instrumentos, arrays estáticos, I/O rápido, limites
do enunciado. O esqueleto de 30–80 linhas que todo problema abaixo usa, com o passo do GUIA em que ele nasce.>

## Progresso

| # | Problema | Juiz | Nível | Passo | Status | Veredito / tempo |
|---|---|---|---|---|---|---|
| 1 | [<título>](<link>) | <juiz> | 🟢 | <n> | [ ] | |

---

## 🟢 Nível 1

### 1. <Título> · [<juiz> <ID>](<link>) 🏆 ✅

- **Dificuldade:** 🟢 (<evidência: rating 1200 / CSES "Introductory" / LeetCode Easy>).
- **Em uma frase:** <o problema, com suas palavras>.
- **Ligação com o lab:** <o que do lab resolve: "é a cobertura exata do passo 4 com colunas …"> · passo <n> · teoria §<x>.
- **Modelagem:** <como reduzir ao algoritmo do lab: linhas = …, colunas = …>.
- **Complexidade e limites:** <n ≤ …, tempo esperado, por que cabe>.
- **Armadilhas:** <casos de borda, overflow, formato de saída>.
- **Pasta:** `problemas/1-<juiz>-<id>-<slug>/` (casos: <quantos, de onde>).

<details><summary>Solução validada (<linguagem>)</summary>

```<linguagem>
// arquivo único, formato de juiz; saída do juiz local: <n>/<n> AC, pior tempo <x> s
```

</details>

### 2. <Título> · [<juiz> <ID>](<link>) 🎤

- **Dificuldade:** 🟢 (<evidência>). **Em uma frase:** <…>. **Ligação com o lab:** <…>.
- **Dica:** <um empurrão, sem entregar a solução>.

---

## 🔵 Nível 2
## 🟡 Nível 3
## 🟠 Nível 4
## 🔴 Nível 5

<!-- Mesmo formato. Do 🟡 em diante, toda proposta tem pelo menos duas dicas graduais em <details>
     (Dica 1: a modelagem; Dica 2: a otimização). Nível sem problema conferido: diga que não achou e o que
     procurou, em vez de inventar. -->

---

## Para continuar

- <documentos do compêndio/repositório local sobre o tema e provas da Maratona/ICPC já analisadas que usam a técnica>.
- <listas dos juízes por tag/técnica (ex.: tag do Codeforces, seção do CSES), com o filtro de dificuldade>.
