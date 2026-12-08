# ARQUITETURA — StateFlow vs SharedFlow (Flow Lab)

> Referência visual: [`arch_android_atualizada.jpeg`](../../../arch_android_atualizada.jpeg) (raiz do repositório).
> Este documento explica **o que foi escolhido para este projeto**, **por quê**, e **o que mudaria** se o app crescesse.
> Compare com [`../../busca_com_debounce/03_projeto_pratico/ARQUITETURA.md`](../../busca_com_debounce/03_projeto_pratico/ARQUITETURA.md), que usa Koin e tem as três camadas completas.

---

## 1. Estrutura escolhida: "Small app", módulo único, uma feature por lab

Seis telas, nenhuma regra de negócio, uma fonte de dados compartilhada. Pela tabela "How to scale this architecture" da imagem, é o caso **1. Small app (single module)**.

```
app/src/main/kotlin/dev/handson/flowlab/
├── FlowLabApp.kt                   Application: cria o AppContainer (DI manual)
├── MainActivity.kt                 CompositionLocalProvider(LocalAppContainer) { AppTheme { AppNavigation() } }
├── core/                           compartilhado entre features
│   ├── di/AppContainer.kt          applicationScope + tickerSource; LocalAppContainer
│   ├── data/TickerSource.kt        fonte fria instrumentada (usada pelos labs 1 e 4)
│   ├── common/ObserveAsEvents.kt   coleta de efeitos ciente de lifecycle (labs 3 e 5)
│   ├── designsystem/Theme.kt       tema Material 3
│   ├── ui/                         LabScaffold, LogPanel, LabPlaceholder (componentes base)
│   └── navigation/                 chaves @Serializable (NavKey) + NavDisplay
└── feature/
    ├── home/presentation/screen/           lista dos labs — sem ViewModel
    ├── coldhot/presentation/               {state, event, viewmodel, screen, component}
    ├── conflation/presentation/            {state, event, viewmodel, screen}
    ├── sharedflowconfig/presentation/      {state, event, effect, viewmodel, screen, component}
    ├── sharingstarted/presentation/        {state, event, viewmodel, screen, component}
    └── events/presentation/                {state, event, effect, viewmodel, screen, component}
```

### Por que os labs não têm `data/` nem `domain/`?
A imagem mostra a feature "completa" (`data/`, `domain/`, `presentation/`). Aqui **não existe** domínio (nenhuma regra de negócio) nem fonte de dados por feature: os labs manipulam flows criados no próprio ViewModel. Criar `domain/model/` vazio seria cerimônia. A regra é: **crie a camada quando houver algo para pôr nela**. O bônus 9.1 do GUIA mostra o primeiro candidato real a `data/` (`PriceRepository`).

### Por que `TickerSource` mora em `core/data/`?
Dois labs a usam. Uma feature nunca importa outra; o que é compartilhado sobe para `core/`. O nome da pasta segue a imagem (`core/database`, `core/network`, …): `core/data` é "dados compartilhados que não são rede nem banco".

### Por que `effect/` só existe em dois labs?
Só os labs 3 e 5 têm algo que acontece **uma vez** (snackbar). Pasta vazia "para seguir o padrão" esconde a informação útil: *esta tela não tem efeitos*.

---

## 2. O contrato MVVM + MVI

```
          <Lab>Event (sealed interface)
 Screen ─────────────────────────────────▶ ViewModel.onEvent(event)
   ▲                                              │
   │  StateFlow<<Lab>UiState> (sealed class)      │
   ├──────────────────────────────────────────────┤
   │  Flow<<Lab>Effect> (sealed interface)        │  Channel(BUFFERED).receiveAsFlow()
   └──────────────────────────────────────────────┘
```

| Peça | Tipo | Exemplo neste projeto | Regra |
|---|---|---|---|
| **State** | `sealed class` | `ColdHotUiState.Cold / Hot`, `SharedFlowConfigUiState.Configuring / Running` | imutável; um único estado ativo; a tela é função dele |
| **Event** | `sealed interface` | `SharedFlowConfigEvent.EmitClicked`, `EventsEvent.MessageShown(id)` | tudo o que o usuário faz; **uma** entrada: `onEvent` |
| **Effect** | `sealed interface` | `SharedFlowConfigEffect.ShowMessage` | acontece uma vez |
| **ViewModel** | `ViewModel` | `EventsViewModel` | expõe só tipos read-only (`StateFlow`, `Flow`, `SharedFlow`) |
| **Route** | `@Composable` | `EventsRoute` | cria o ViewModel (initializer), coleta estado e efeitos |
| **Screen** | `@Composable` | `EventsScreen` | stateless: `(state, onEvent)`; tem `@Preview` |

### Desvios conscientes (e por que só num laboratório)
- **Labs 1 e 4 expõem flows extras** (`coldTicks`, `hotTicks`, `strategies`). O experimento **é** a coleta: a tela precisa coletar o mesmo flow duas vezes ou coletar cinco `StateFlow`s independentes. Num app de produto, a tela só veria `uiState`.
- **Lab 5 expõe dois flows de efeitos** (`sharedEffects`, `channelEffects`) para comparar estratégias. Num app real, escolha **uma** por projeto.
- **`EventsEvent.EffectReceived`** existe só para o placar. Num app real a UI não avisa o ViewModel que recebeu um efeito — exceto na estratégia "estado + ack", onde o ack é o próprio contrato.

### `sealed class` com campos comuns
Quando todos os estados compartilham dados, declare-os `abstract` na raiz (`ColdHotUiState.producerStarts`, `EventsUiState.scores`). A tela lê `state.scores` sem `when`, e o `when` fica só para o que de fato muda entre os modos.

### Alternativa: `data class` com campos `sealed`
O lab 2 tem três experimentos independentes. A escolha foi "um resultado por vez" (`sealed class` com uma subclasse por resultado). Se a tela precisasse mostrar os três ao mesmo tempo, o natural seria:
```kotlin
data class ConflationUiState(
  val conflation: ExperimentState<ConflationResult> = ExperimentState.NotRun,
  val equality: ExperimentState<EqualityResult> = ExperimentState.NotRun,
  val lostUpdate: ExperimentState<LostUpdateResult> = ExperimentState.NotRun,
)
sealed class ExperimentState<out T> {
  data object NotRun : ExperimentState<Nothing>()
  data object Running : ExperimentState<Nothing>()
  data class Done<T>(val result: T) : ExperimentState<T>()
}
```
| | `sealed class` na raiz (usada) | `data class` com campos `sealed` |
|---|---|---|
| Estados impossíveis | não compilam | cada campo é seguro, mas combinações são livres |
| Partes independentes na mesma tela | desajeitado | natural |
| `when` exaustivo | na tela inteira | por seção |

---

## 3. Use cases: por que não há nenhum

A convenção do repositório: **use case só existe se houver regra de negócio compartilhada por mais de um ViewModel**. Aqui não há regra de negócio nenhuma: cada ViewModel é a própria demonstração.

**Onde um use case entraria:** no bônus 9.1 (`PriceRepository`), se duas telas precisassem da mesma regra — por exemplo, "alerta quando o preço varia mais de 5% em 1 minuto". Aí `feature/prices/domain/usecase/ObservePriceAlertsUseCase` combinaria `priceRepository.price(symbol)` com uma janela (`scan`) e seria usado pela tela de detalhe e por um widget. Enquanto só uma tela usa, a regra fica no ViewModel dela.

---

## 4. Efeitos one-shot: as três opções (o lab 5 compara ao vivo)

| Opção | Perde evento em background? | Duplica? | Sobrevive à morte de processo? | Quando usar |
|---|---|---|---|---|
| `MutableSharedFlow()` padrão | **sim** | não | não | broadcast genuíno, perda aceitável |
| `MutableSharedFlow(replay = 1)` | não | **sim** (a cada re-subscrição) | não | quase nunca para eventos |
| `Channel(BUFFERED).receiveAsFlow()` + `ObserveAsEvents` | não (bufferiza) | não | não | um consumidor por tela; padrão deste repositório (lab 3) |
| Evento como estado + ack | não | não | sim (com `SavedStateHandle`) | recomendação oficial; o que não pode se perder |
| UI navega direto (sem ViewModel) | — | — | — | clique sem lógica: a Home faz isso |

O detalhe que separa sênior de pleno está no `ObserveAsEvents`: `repeatOnLifecycle(STARTED)` + `Dispatchers.Main.immediate` (teoria §5.2).

---

## 5. Injeção de dependência: por que MANUAL aqui

Os outros dois projetos do tema `flow/` usam Koin. Este, de propósito, não usa biblioteca:

```kotlin
// FlowLabApp.onCreate
container = AppContainer()

// MainActivity
CompositionLocalProvider(LocalAppContainer provides container) { … }

// Route
val container = LocalAppContainer.current
val viewModel: ColdHotViewModel = viewModel { ColdHotViewModel(container.tickerSource) }
```

**Por que basta:** o grafo tem dois nós (`applicationScope`, `tickerSource`) e nenhum ViewModel tem mais de uma dependência. Uma biblioteca adicionaria configuração sem resolver problema.

**O que você ganha estudando assim:**
- Ver que "DI" é só **quem cria o quê e quanto tempo vive**. O `AppContainer` vive o processo; o ViewModel vive a entrada do back stack (decorator do Nav3); o `viewModelScope` vive o ViewModel.
- Entender o que o Koin/Hilt fazem por você: o `viewModel { }` com *initializer* é exatamente o `ViewModelProvider.Factory` que o `koinViewModel()` monta. O `createSavedStateHandle()` (bônus 9.2) é o que `viewModelOf(::X)` injeta sozinho.

| | Manual (escolhido) | Koin | Hilt |
|---|---|---|---|
| Configuração | zero dependências | DSL em Kotlin | anotações + KSP |
| Erros de grafo | compile time (é só código) | runtime (`verify()` em teste) | compile time |
| `SavedStateHandle` | `createSavedStateHandle()` no initializer | automático (`viewModelOf`) | automático |
| Argumento de navegação no ViewModel | parâmetro do initializer | `parametersOf(id)` | `@AssistedInject` |
| Escala até | poucos nós / protótipos | apps pequenos e médios, KMP | apps grandes Android-only |
| Sinal de que passou do limite | o container vira um "god object", ordem de criação manual, factories duplicadas | — | — |

**Cuidados da versão manual:**
- `CompositionLocal` não é "service locator global": ele só é lido na Route, e o ViewModel recebe dependências **pelo construtor** (testável sem Compose).
- Nunca guarde `Context` de Activity no container (vazamento). Se precisar, use `applicationContext`.
- Em testes, o container não aparece: instancie o ViewModel com fakes (veja `ColdHotTest`).

---

## 6. Escopos de coroutine (tema central deste projeto)

| Escopo | Vive | Usado para | Neste projeto |
|---|---|---|---|
| `viewModelScope` | entrada do back stack | `stateIn` de estado de tela, ações do usuário | todos os labs |
| `applicationScope` (injetado, `SupervisorJob`) | processo | `shareIn`/`stateIn` de fontes caras compartilhadas entre telas | bônus 9.1 (`PriceRepository`) |
| `backgroundScope` (teste) | o teste | coletores infinitos e `stateIn` em `runTest` | `SharingStartedTest`, `BonusTest` |
| `GlobalScope`, `CoroutineScope(Dispatchers.Default)` solto | para sempre, sem dono | ❌ nunca | armadilha 16 da teoria |

O `applicationScope` é criado **uma vez**, no container, e **injetado**. Isso permite trocá-lo por `backgroundScope` em teste (é o que `BonusTest` faz).

---

## 7. Como este projeto escalaria (as 4 fases da imagem)

### Fase 1 — Small app (hoje)
Módulo único, `core/` + `feature/<lab>/`.

### Fase 2 — Medium app
Mais labs (`backpressure`, `operadores_de_flow`…) como novas pastas em `feature/`. A Home continua uma lista. Ainda módulo único.

### Fase 3 — Large app: multi-módulo
```
:app                          monta o AppContainer e o NavDisplay
:core:designsystem            Theme, LabScaffold, LogPanel
:core:navigation              NavKeys
:core:common                  ObserveAsEvents
:core:data                    TickerSource, PriceRepository
:core:testing                 MainDispatcherRule, fakes
:feature:coldhot              (um módulo por lab)
:feature:events
…
```
- Com DI manual em multi-módulo, cada feature expõe uma **função de entrada** que recebe só o que precisa (`fun EntryProviderScope<NavKey>.coldHotEntry(ticker: TickerSource, onBack: () -> Unit)`), e o `:app` passa as dependências. É o ponto em que Koin (`koin-compose-navigation3`) ou Hilt começam a pagar o custo.
- Convention plugins em `build-logic/` (o `buildSrc/` da imagem) para não repetir `compileSdk`/Compose em cada módulo (tema `build_e_gradle/convention_plugins`).

### Fase 4 — Enterprise
Mesma ideia com módulos `api`/`impl` por feature e regras de dependência verificadas no CI.
