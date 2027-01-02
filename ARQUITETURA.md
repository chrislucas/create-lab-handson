# ARQUITETURA PADRÃO dos laboratórios hands-on

> Referência visual: [`arch_android_atualizada.jpeg`](arch_android_atualizada.jpeg) (Clean Architecture + MVVM + modularização por feature).
> Este documento vale para **todos** os projetos. O `ARQUITETURA.md` de cada projeto não repete o que está aqui: ele explica as escolhas **daquele** projeto, os desvios e onde cada mecanismo do tema mora ([modelo](modelos/ARQUITETURA_projeto.md)).
> Implementação de referência: [`esqueleto/`](esqueleto/) (compila e passa nos testes).

---

## 1. Princípios

1. **Feature primeiro.** O código se organiza por feature; cada feature tem as camadas que usa.
2. **Fluxo unidirecional.** `Screen → Event → ViewModel → State/Effect → Screen`.
3. **Regra de dependência:** `presentation → domain ← data`. Feature nunca importa feature; o que é compartilhado sobe para `core/`.
4. **Crie a camada quando houver algo para pôr nela.** Pasta vazia "para seguir o padrão" esconde informação. (No esqueleto, as pastas que o GUIA vai preencher têm `.gitkeep`.)
5. **Comece simples, escale quando doer.** Módulo único até haver motivo (§11).

---

## 2. Stack padrão

| Área | Escolha | Observação |
|---|---|---|
| Linguagem | Kotlin 2.5 | AGP 9 tem Kotlin embutido: **não** aplicar `org.jetbrains.kotlin.android` |
| Build | AGP 9.5, Gradle 9.9, version catalog, JDK toolchain 17 | `compileSdk 37.1`, `targetSdk 37`, `minSdk 26` |
| UI | Jetpack Compose (BOM 2026.12) + Material 3 | nada de XML de layout |
| Navegação | Navigation 3 | chaves `@Serializable : NavKey`, back stack é uma lista sua |
| Async | Coroutines 1.11 + Flow | |
| DI | manual (`AppContainer`) ou Koin 4.2 | regra de escolha em §6; Hilt só como bônus/tema |
| Rede (se houver) | OkHttp 5 / Retrofit 3, `mockwebserver3` nos testes | prefira fake local quando a rede não é o tema |
| Testes | JUnit4, `kotlinx-coroutines-test`, Turbine | Robolectric/instrumentação só se o tema exigir |

Versões exatas: [`esqueleto/gradle/libs.versions.toml`](esqueleto/gradle/libs.versions.toml). A imagem cita Retrofit, Room, DataStore e MockK como stack típica de produto; num laboratório, use-os **só se forem o tema** ou se um fake não servir.

---

## 3. Estrutura de pastas (Small app, módulo único)

```
<projeto>/                                   = TEMA/<nome-do-lab>
├── settings.gradle.kts · build.gradle.kts · gradle/libs.versions.toml
└── app/src/
    ├── main/kotlin/dev/handson/<algolab>/
    │   ├── <AlgoLab>App.kt                  Application: cria o AppContainer (ou startKoin)
    │   ├── MainActivity.kt                  setContent { AppTheme { AppNavigation() } }
    │   ├── core/                            compartilhado entre features
    │   │   ├── designsystem/                Theme (cores, tipografia)
    │   │   ├── ui/                          LabScaffold, LogPanel, MetricTile, ChoiceRow, LabPlaceholder
    │   │   ├── navigation/                  AppDestinations (NavKeys) + AppNavigation (NavDisplay)
    │   │   ├── di/                          AppContainer (manual) ou AppModules (Koin)
    │   │   ├── common/                      ObserveAsEvents, utilitários, instrumentos (diário, relógio)
    │   │   ├── network/ · database/ · datastore/     só se existirem
    │   │   └── <instrumento>/               ex.: legacy/, fake/ — fontes falsas compartilhadas
    │   └── feature/
    │       ├── home/presentation/screen/    lista de labs (sem ViewModel)
    │       └── <feature>/                   um lab = uma feature
    │           ├── data/
    │           │   ├── remote/              APIs, DTOs, fontes externas
    │           │   ├── local/               arquivo, banco, cache
    │           │   ├── repository/          implementações dos contratos de domain/
    │           │   └── mapper/              DTO ↔ domínio
    │           ├── domain/
    │           │   ├── model/               modelos de domínio (imutáveis)
    │           │   ├── repository/          interfaces
    │           │   ├── engine/              lógica pura que não é use case (ver abaixo)
    │           │   └── usecase/             só com regra compartilhada (§7)
    │           └── presentation/
    │               ├── state/               <Feature>UiState
    │               ├── event/               <Feature>Event
    │               ├── effect/              <Feature>Effect (só se houver one-shot)
    │               ├── viewmodel/           <Feature>ViewModel
    │               ├── screen/              <Feature>Route + <Feature>Screen
    │               └── component/           composables só desta feature
    └── test/kotlin/dev/handson/<algolab>/
        ├── testing/MainDispatcherRule.kt    (+ fakes compartilhados)
        └── feature/<feature>/…              espelha main/
```

**Pastas extras aceitas** (nomeie pela fronteira que ela cruza, não por convenção):

| Pasta | Quando | Exemplo |
|---|---|---|
| `domain/engine/` | lógica pura e testável na JVM que não orquestra repositórios nem pertence ao ViewModel | contador de primos, regras de validação, motor de um experimento |
| `data/platform/` | a "fonte de dados" é o sistema operacional | `JobScheduler`, `JobService` |
| `data/work/` | adaptadores do WorkManager | worker, scheduler, mapper de `WorkInfo` |
| `data/source/`, `data/sdk/`, `data/sensor/` | pontes para APIs de terceiros/callback | `callbackFlow`, `suspendCancellableCoroutine` |

**Nomes:** pacote `dev.handson.<algolab>`; classes `<Feature>UiState`, `<Feature>Event`, `<Feature>Effect`, `<Feature>ViewModel`, `<Feature>Route`, `<Feature>Screen`; chave de navegação `<Feature>Destination`.

---

## 4. O contrato MVVM + MVI

```
          <Feature>Event (sealed interface)
 Screen ─────────────────────────────────────▶ ViewModel.onEvent(event)
   ▲                                                  │
   │  StateFlow<<Feature>UiState> (sealed class)      │
   ├──────────────────────────────────────────────────┤
   │  Flow<<Feature>Effect> (sealed interface)        │  Channel(BUFFERED).receiveAsFlow()
   └──────────────────────────────────────────────────┘
```

| Peça | Tipo | Regra |
|---|---|---|
| **State** | `sealed class <Feature>UiState` (subclasses `data object`/`data class`) | imutável; um estado ativo; a tela é função dele. Campos comuns a todos os estados: `abstract val` na raiz |
| **Event** | `sealed interface <Feature>Event` | tudo o que o usuário faz; **uma** entrada: `fun onEvent(event)` |
| **Effect** | `sealed interface <Feature>Effect` | acontece uma vez (snackbar, navegação). Só exista se houver algo one-shot |
| **ViewModel** | `ViewModel` | expõe só `StateFlow`/`Flow` read-only; dependências pelo construtor |
| **Route** | `@Composable <Feature>Route` | obtém o ViewModel, `collectAsStateWithLifecycle()`, `ObserveAsEvents(effects)` |
| **Screen** | `@Composable <Feature>Screen(state, onEvent)` | stateless, com `@Preview` |

```kotlin
sealed class CounterUiState {
  abstract val log: List<String>                       // campo comum: a tela lê sem `when`
  data class Idle(override val log: List<String> = emptyList()) : CounterUiState()
  data class Running(val progress: Int, override val log: List<String>) : CounterUiState()
}

sealed interface CounterEvent {
  data object StartClicked : CounterEvent
  data object CancelClicked : CounterEvent
}

sealed interface CounterEffect {
  data class ShowMessage(val text: String) : CounterEffect
}

class CounterViewModel(private val engine: CounterEngine) : ViewModel() {
  private val _state = MutableStateFlow<CounterUiState>(CounterUiState.Idle())
  val state: StateFlow<CounterUiState> = _state.asStateFlow()

  private val _effects = Channel<CounterEffect>(Channel.BUFFERED)
  val effects: Flow<CounterEffect> = _effects.receiveAsFlow()

  fun onEvent(event: CounterEvent) {
    when (event) {
      CounterEvent.StartClicked -> start()
      CounterEvent.CancelClicked -> cancel()
    }
  }
  // …
}

@Composable
fun CounterRoute(onBack: () -> Unit) {
  val container = LocalAppContainer.current
  val viewModel: CounterViewModel = viewModel { CounterViewModel(container.counterEngine) }
  val state by viewModel.state.collectAsStateWithLifecycle()
  val snackbar = remember { SnackbarHostState() }
  val scope = rememberCoroutineScope()
  ObserveAsEvents(viewModel.effects) { effect ->
    when (effect) {
      is CounterEffect.ShowMessage -> scope.launch { snackbar.showSnackbar(effect.text) }
    }
  }
  CounterScreen(state, viewModel::onEvent, onBack, snackbar)
}
```

**Estado derivado de fontes reativas:** `combine(...).stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), inicial)`. **Estado local:** `MutableStateFlow` + `update {}`.

---

## 5. Alternativas de estado e de efeitos (para discutir no projeto quando relevante)

| Estado | `sealed class` na raiz (padrão) | `data class` com campos `sealed` |
|---|---|---|
| Estados impossíveis | não compilam | cada campo é seguro; combinações são livres |
| Partes independentes na mesma tela | desajeitado | natural |
| `when` exaustivo | na tela inteira | por seção |

| Efeito one-shot | Perde em background? | Duplica? | Sobrevive a process death? | Uso |
|---|---|---|---|---|
| `MutableSharedFlow()` | **sim** | não | não | broadcast em que perda é aceitável |
| `MutableSharedFlow(replay = 1)` | não | **sim** | não | quase nunca para eventos |
| `Channel(BUFFERED).receiveAsFlow()` + `ObserveAsEvents` | não | não | não | **padrão**: um consumidor por tela |
| Evento como estado + ack | não | não | sim (com `SavedStateHandle`) | recomendação oficial para o que não pode se perder |

`ObserveAsEvents` (pronto em `core/common`) coleta com `repeatOnLifecycle(STARTED)` em `Dispatchers.Main.immediate`, fechando a janela em que o efeito sai do `Channel` e a coroutine é cancelada antes de ser despachada.

---

## 6. Injeção de dependência

**Regra de escolha:**

| Situação | DI |
|---|---|
| Grafo pequeno (poucos singletons, ViewModels com 0–2 dependências) | **manual** (`AppContainer`, padrão do esqueleto) |
| Grafo de verdade: rede + repositórios + vários ViewModels, ou consumidores que o sistema cria (Worker, Service) | **Koin** |
| O tema é DI, ou o bônus é "migrar para Hilt" | Hilt |

**Manual** (esqueleto): `AppContainer` criado no `Application`, exposto às Routes por `LocalAppContainer`. Singleton = `val x by lazy { … }`; factory = `fun newX()`. A Route faz `viewModel { XViewModel(container.dep) }` (o initializer **é** o `ViewModelProvider.Factory`); `createSavedStateHandle()` no initializer quando precisar de `SavedStateHandle`. O `CompositionLocal` só é lido na Route; o ViewModel recebe tudo pelo construtor (testável sem Compose). Nunca guarde `Context` de Activity.

**Koin:** `startKoin { androidContext(); modules(appModules) }` no `Application`; `koinViewModel()` na Route. Armadilhas em [`GOTCHAS.md`](GOTCHAS.md#koin) (`viewModelOf` com parâmetros default, workers, Robolectric).

| | Manual | Koin | Hilt |
|---|---|---|---|
| Configuração | zero dependências | DSL Kotlin | anotações + KSP |
| Erros de grafo | compile time | runtime (`verify()` em teste) | compile time |
| Argumento de navegação no VM | parâmetro do initializer | `parametersOf(id)` | `@AssistedInject` |
| Escala até | poucos nós | apps pequenos/médios, KMP | apps grandes Android-only |

---

## 7. Use cases

Só existe use case se houver **regra de negócio compartilhada por mais de um ViewModel**. Enquanto uma tela usa a regra, ela fica no ViewModel ou num `domain/engine`. O `ARQUITETURA.md` do projeto diz **onde** um use case entraria e por que não entrou.

---

## 8. Escopos e threads

| Escopo | Vive | Para |
|---|---|---|
| `viewModelScope` | a entrada do back stack (decorator do Nav3) | estado de tela, ações do usuário |
| `applicationScope` (`SupervisorJob`, criado no container e **injetado**) | o processo | fontes caras compartilhadas (`shareIn`/`stateIn`), escritas que devem terminar se a tela fechar |
| WorkManager | além do processo | trabalho que **tem** de acontecer |
| `backgroundScope` (teste) | o teste | coletores infinitos em `runTest` |
| `GlobalScope` / `CoroutineScope(...)` solto | sem dono | ❌ nunca |

Dispatchers e relógio são **parâmetros** (com default) para que os testes os troquem.

---

## 9. Navegação (Navigation 3)

`AppNavigation` (pronto) tem `rememberNavBackStack(HomeDestination)`, `NavDisplay` com `rememberSaveableStateHolderNavEntryDecorator()` + `rememberViewModelStoreNavEntryDecorator()` e um `entryProvider` com uma entrada por lab. No esqueleto, cada entrada mostra `LabPlaceholder("<Lab>", guideStep = N)`; o passo N do GUIA troca pelo `<Feature>Route`. A Home não tem ViewModel (clique sem lógica navega direto).

---

## 10. Testes

| Nível | O quê | Ferramentas |
|---|---|---|
| Função pura / engine | regras, motores dos experimentos | JUnit |
| Fonte/repositório | fakes com contadores, flows | `runTest`, tempo virtual, Turbine |
| ViewModel | eventos → estados/efeitos | `MainDispatcherRule`, Turbine |
| Integração com Android | Worker, Room, Compose UI | Robolectric ou instrumentação, **só se o tema exigir** |
| Orçamento de recomposições | cada interação de cada tela: gesto contínuo = 0 (`PROMPT.md` §5) | `RecompositionTracer` (no `esqueleto/`), Compose test, Robolectric |
| Runtime real | process death, freezer, jank, memória | emulador/aparelho + `adb`/Perfetto/Layout Inspector (🔬 no GUIA) |

Cada 💥 do GUIA tem um teste que **falha** com o bug e **passa** com a correção, sempre que o sintoma for testável na JVM.

---

## 11. Como escalar (as 4 fases da imagem)

| Fase | Quando | Forma |
|---|---|---|
| 1. Small app (padrão dos labs) | 5–10 telas | módulo único, `core/` + `feature/<x>/` |
| 2. Medium app | 20–50 telas | ainda módulo único; mais features; `core/` cresce |
| 3. Large app | 50+ telas, vários devs | `:app`, `:core:{designsystem,ui,navigation,network,database,testing}`, `:feature:<x>`; convention plugins em `build-logic/` |
| 4. Enterprise | muitos times | `:feature:<x>:api` / `:impl`, regras de dependência verificadas no CI, donos por módulo |

Com DI manual em multi-módulo, cada feature expõe uma função de entrada (`fun EntryProviderScope<NavKey>.xEntry(deps…)`) e o `:app` passa as dependências; é o ponto em que Koin/Hilt passam a pagar o custo. O `ARQUITETURA.md` de cada projeto mostra **como os módulos daquele projeto** ficariam na fase 3 e o que de específico do tema quebraria na migração.

---

## 12. Instrumentos × assunto

O esqueleto traz pronto o que **não** é o tema, para o usuário gastar tempo só com o que é:

| Pronto no esqueleto (instrumentos) | O usuário escreve (o assunto, via GUIA) |
|---|---|
| Gradle, catálogo, manifesto, tema, logo do lab, Activity/Application | toda a lógica do tema, ViewModels, telas dos labs |
| navegação com placeholders, Home | as Routes que substituem os placeholders |
| `core/ui` (LabScaffold, LogPanel, MetricTile, ChoiceRow), `ObserveAsEvents` | componentes específicos dos labs |
| fakes que **contam** o que importa (duplicatas, requisições, perdas), diário, relógio injetável | os testes que provam cada correção |
| `MainDispatcherRule` + testes de fumaça dos instrumentos | |

---

## 13. Desvios conscientes

Um laboratório pode expor mais do que um app de produto (ex.: o ViewModel expõe dois flows para a tela compará-los, ou duas estratégias de efeito convivem). Todo desvio é registrado no `ARQUITETURA.md` do projeto com "por que aqui" e "como seria num app real".
