<!--
MODELO de ARQUITETURA.md de um lab de software (algoritmo, estrutura de dados, sistemas, ferramenta).
Não repita os padrões gerais: linke para KIT/software/ARQUITETURA_SOFTWARE.md e KIT/software/LINGUAGENS.md.
Escreva só o que é DESTE projeto. A seção 3 ("onde mora cada mecanismo") é a mais importante.
-->
# ARQUITETURA: <Algo Lab> (<Tema>)

> Padrão geral: [`create-lab-handson/software/ARQUITETURA_SOFTWARE.md`](<caminho>) e, para a linguagem, [`LINGUAGENS.md`](<caminho>).
> Aqui: o que foi escolhido **neste** projeto, por quê, e o que mudaria se ele virasse uma biblioteca de verdade.

---

## 1. Tipo, linguagem e projeto

| Item | Escolha | Evidência / motivo |
|---|---|---|
| Tipo | <algoritmo / estrutura de dados / sistemas / linguagens / ferramenta> | <descrição: "…"> |
| Linguagem e versão | <ex.: Kotlin 2.5.0, JDK 25> | <ex.: projeto existente no destino; `Linguagem:` do pedido> |
| Projeto | <esqueleto do kit / PROJETO existente em …> | <PROMPT_SOFTWARE §1.4> |
| Testes, lint, benchmark | <ex.: kotlin.test + forAll; allWarningsAsErrors; measure na CLI> | |
| Bibliotecas além da padrão | <nenhuma / qual e para quê> | |

## 2. Estrutura

```
<árvore do projeto: ✅ = instrumento pronto · "passo N" = onde nasce>
```

### Por que <decisão não óbvia: ex.: "índices em arrays em vez de objetos ligados">?

## 3. Onde mora cada mecanismo do tema

| Mecanismo | Camada | Arquivo | Complexidade | Teste que o prova |
|---|---|---|---|---|
| <ex.: cover/uncover> | núcleo | `dlx/Matrix.kt` | O(linhas × colunas tocadas) | invariante: uncover desfaz cover (passo 3) |
| <ex.: escolha da coluna (MRV)> | variante | `dlx/ColumnChoice.kt` | O(colunas) por nível | contador de nós (passo 6) |
| <ex.: sudoku → cobertura exata> | aplicação | `sudoku/Encoding.kt` | 729 linhas × 324 colunas | instâncias de `testdata/` (passo 8) |

## 4. Experimentos da CLI

| Experimento | Passo | Argumentos | O que imprime |
|---|---|---|---|
| `<nome>` | <n> | `<args>` | <resultado, contadores, trace> |

## 5. Testes deste projeto

| Nível | O quê | Quantos | Ferramenta |
|---|---|---|---|
| exemplo | <casos das fontes> | | |
| invariante | <…> | | |
| propriedade × oráculo | <…; n casos, seed> | | `forAll` |
| aplicação | <instâncias conhecidas> | | |
| contador (regressão de desempenho) | <…> | | |

O que fica fora dos testes, de propósito, e como se observa (🔬 no GUIA: benchmark, tabela de crescimento).

### Versão de competição

Onde está o esqueleto de juiz (passo <n>), o que ele corta da versão do lab e a prova de que as duas concordam (instâncias de `testdata/`). Problemas resolvidos em `04_problemas.md`: <quantos, por nível>.

## 6. Medições de referência

| Medição | Máquina | Resultado | Passo |
|---|---|---|---|
| <ex.: tabela de crescimento N-rainhas, n = 4…12> | <ex.: MacBook M-series, macOS, JDK 25> | <…> | <n> |

## 7. Desvios conscientes

- **<desvio>**: por que aqui; como seria numa biblioteca de verdade.

## 8. Como este projeto escalaria

- **Biblioteca:** <API pública, genéricos, erros, fuzzing, benchmarks no CI>.
- **Produção:** <paralelismo, memória, limites e cancelamento, métricas>.
- **Alternativas:** <quando trocar por um solver/biblioteca consolidada e qual>.
