<!--
MODELO de TEMA/03_projeto_pratico/ARQUITETURA.md.
Não repita o padrão geral (create-lab-handson/ARQUITETURA.md): linke para ele e escreva só o que é
DESTE projeto. A seção 3 ("onde mora cada mecanismo") é a mais importante: é onde o tema encontra a arquitetura.
-->
# ARQUITETURA — <Algo Lab> (<Tema>)

> Padrão geral (stack, contrato MVVM+MVI, DI, testes, fases de escala): [`create-lab-handson/ARQUITETURA.md`](<caminho relativo>/create-lab-handson/ARQUITETURA.md). Imagem: [`arch_android_atualizada.jpeg`](<caminho relativo>/create-lab-handson/arch_android_atualizada.jpeg).
> Aqui: o que foi escolhido **neste** projeto, por quê, e o que mudaria se o app crescesse.

---

## 1. Estrutura escolhida

<Fase da imagem (normalmente "1. Small app"), quantas features e por quê.>

```
app/src/main/kotlin/dev/handson/<algolab>/
├── <AlgoLab>App.kt          <o que faz>
├── core/                    <só o que este projeto acrescentou ao esqueleto, com uma linha cada>
└── feature/
    ├── home/
    └── <feature>/           <lab: o que demonstra>
        ├── domain/…
        ├── data/…
        └── presentation/…
```

### Por que <decisão de estrutura não óbvia>?
<ex.: por que existe domain/engine; por que a feature X não tem data/; por que um instrumento mora em core/.>

## 2. O contrato MVVM + MVI neste projeto

| Feature | State (`sealed class`) | Event (`sealed interface`) | Effect | Como o estado nasce |
|---|---|---|---|---|
| <feature> | `<Estados>` | `<Eventos principais>` | `<Efeitos>` ou nenhum | `MutableStateFlow` / `combine(…).stateIn(WhileSubscribed(5_000))` |

## 3. Onde mora cada mecanismo do tema

| Trabalho / mecanismo | Camada | Dono do tempo de vida / escopo | Por quê |
|---|---|---|---|
| <ex.: cálculo pesado> | domain/engine | quem chama | Kotlin puro, testável na JVM |

Consequências: <ex.: "o ViewModel não importa nada de androidx.work">.
Antipadrões evitados: <lista curta ligada à teoria §5>.

## 4. Use cases

<Por que não há (ou por que há). Onde entraria o primeiro, e qual mudança de produto o justificaria.>

## 5. Injeção de dependência

<Manual ou Koin, pela regra do padrão §6. O grafo (singletons, factories). Onde a DI "morde" neste tema.>

## 6. Testes deste projeto

| Nível | O quê | Ferramentas |
|---|---|---|
| <nível> | <classes> | <ferramentas> |

<O que fica fora dos testes automatizados de propósito, e como se observa (🔬 no GUIA).>

## 7. Desvios conscientes

- **<desvio>**: por que aqui; como seria num app de produto.

## 8. Como este projeto escalaria

- **Fase 2 (medium):** <o que mudaria no produto real>.
- **Fase 3 (multi-módulo):**
  ```
  :app
  :core:<…>
  :feature:<…>
  ```
  <O que deste tema quebra na migração (ex.: nomes de classe persistidos, IDs, namespaces).>
- **Fase 4 (enterprise):** <plataforma, donos, métricas, CI>.
