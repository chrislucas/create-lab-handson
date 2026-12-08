# Prompt reutilizável — gerar um projeto prático (hands-on) para um tema de estudo

> Copie o bloco abaixo para o Claude Code (ou outro assistente), aberto na raiz de `medium-android-interview`.
> Troque só o que está entre `{{ }}`. O resto é o contrato que mantém todos os projetos consistentes
> com os que já existem (busca_com_debounce, stateflow_vs_sharedflow, server_sent_events, backpressure,
> workmanager_vs_jobscheduler_vs_thread).

---

```text
Crie o projeto prático do tema {{CAMINHO_DO_TEMA}} (ex.: coroutines/cancelamento_cooperativo).

CONTEXTO
- Estou me preparando para entrevistas Android sênior/staff.
- A pasta do tema tem 01_teoria.md e 02_perguntas_e_respostas.md. Leia os dois inteiros antes de começar:
  o projeto existe para eu praticar exatamente o que está lá, incluindo as armadilhas da seção ⚠️.
- Use como modelo de forma e tom os projetos que já existem:
  flow/busca_com_debounce/android-debounce-typing-search/03_projeto_pratico, flow/stateflow_vs_sharedflow/android-stateflow-and-sharedflow/03_projeto_pratico,
  flow/server_sent_events/android-server-sent-event/03_projeto_pratico, flow/backpressure/03_projeto_pratico e
  trabalho_em_background/workmanager_vs_jobscheduler_vs_thread/03_projeto_pratico (modelo para temas
  "de sistema": labs + diário que sobrevive ao processo + experimentos com adb).
  Leia o README, o GUIA e a ARQUITETURA de pelo menos um.

OBJETIVO: HANDS-ON, NÃO UM APP PRONTO
- Eu vou digitar o código. Entregue um ESQUELETO que compila e roda + um GUIA passo a passo.
- O esqueleto contém só o que não é o foco do tema: Gradle, tema visual, Activity, Application,
  pastas da arquitetura (com .gitkeep), dados fake/estáticos e infraestrutura (ex.: servidor local).
- Todo o código do tema fica no GUIA.md, em passos incrementais, com exemplos de código.
- Inclua passos em que eu ERRO DE PROPÓSITO: primeiro a versão ingênua (a do artigo, com o bug),
  depois observo o bug (log, teste, comportamento), depois corrijo. Errar e entender é o objetivo.
- Partes que eu devo escrever sozinho ficam como exercício, com dica e a solução dentro de
  <details><summary>Solução</summary> ... </details>.

STACK (obrigatório)
- Android nativo, Kotlin, Jetpack Compose + Material 3. Nada de XML de layout.
- Versões: copie gradle/libs.versions.toml de um projeto existente e só atualize se houver versão
  estável mais nova (AGP 9 com Kotlin embutido: não aplique org.jetbrains.kotlin.android).
  compileSdk { version = release(37) { minorApiLevel = 1 } }, minSdk 26, JDK toolchain 17.
- Navegação (se houver mais de uma tela): Navigation 3 (androidx.navigation3), back stack com
  rememberNavBackStack + chaves @Serializable : NavKey, entryDecorators com
  rememberSaveableStateHolderNavEntryDecorator() e rememberViewModelStoreNavEntryDecorator().
- Injeção de dependência: Koin (koin-bom, koin-android, koin-androidx-compose) quando houver um
  grafo de verdade (rede, repositório, mais de um ViewModel com dependências). Se o projeto for
  simples, NÃO use biblioteca: construa as dependências à mão (AppContainer) e explique a escolha.
- Testes: JUnit4, kotlinx-coroutines-test (runTest, backgroundScope, tempo virtual), Turbine.
  MockWebServer (mockwebserver3) quando houver rede. Sem Robolectric/instrumentação, salvo se o
  tema exigir (ex.: WorkManager: Robolectric 4.18 com robolectric.properties sdk=35 enquanto o
  toolchain for JDK 17, e @Config(application = Application::class) se o Application inicia o Koin).
- Koin: viewModelOf/factoryOf resolvem TODOS os parâmetros do construtor, inclusive os que têm
  default (ex.: CoroutineDispatcher). Nesses casos use viewModel { X(get(), get()) }.

ARQUITETURA (obrigatório)
- MVVM + MVI, fluxo unidirecional: Screen → Event → ViewModel → State/Effect → Screen.
- Estado de tela: sealed class <Feature>UiState (subclasses data object / data class imutáveis).
- Eventos do usuário (intents): sealed interface <Feature>Event. O ViewModel expõe UMA entrada:
  fun onEvent(event: <Feature>Event).
- Efeitos one-shot (navegação, snackbar): sealed interface <Feature>Effect, entregues por
  Channel(BUFFERED).receiveAsFlow() e coletados na UI com ObserveAsEvents (repeatOnLifecycle +
  Dispatchers.Main.immediate). Discuta no guia a alternativa "evento como estado + ack".
- ViewModel expõe StateFlow<UiState> (stateIn(viewModelScope, WhileSubscribed(5_000), ...)
  quando o estado deriva de fontes reativas) e Flow<Effect>. Nunca expõe tipos mutáveis.
- Screen dividida em duas: <Feature>Route (pega o ViewModel, coleta estado/efeitos) e
  <Feature>Screen (stateless, recebe state + onEvent, tem @Preview).
- UseCase: NÃO crie, a menos que exista regra de negócio compartilhada por mais de um ViewModel.
  Se não criar, diga no ARQUITETURA.md onde ele entraria e por que não entrou.
- Estrutura de pastas: siga a imagem arch_android_atualizada.jpeg (raiz do repositório), no nível
  "Small app / single module": app/…/core/{designsystem,navigation,di,common,network,…} e
  app/…/feature/<nome>/{data/{remote,repository,mapper}, domain/{model,repository},
  presentation/{screen,component,state,event,effect,viewmodel}}.
  Crie só as pastas que o projeto usa; código compartilhado entre features vai para core/.

ENTREGÁVEIS em {{CAMINHO_DO_TEMA}}/03_projeto_pratico/
1. Projeto Gradle completo (settings, wrapper, libs.versions.toml, app/build.gradle.kts,
   .gitignore). O esqueleto TEM de compilar e rodar: ./gradlew :app:assembleDebug e
   ./gradlew :app:testDebugUnitTest devem passar antes de você terminar.
   Rode o build (com local.properties apontando para o SDK) e corrija o que falhar.
2. README.md: o que o app faz, o que vou aprender (ligado às seções da teoria), pré-requisitos,
   como rodar, mapa dos documentos, checklist dos passos, perguntas de entrevista que o projeto cobre.
3. GUIA.md: passo a passo. Cada passo tem:
   🎯 Objetivo · 📚 Conceito (curto, com link para a seção de ../01_teoria.md) ·
   🛠️ Implementação (arquivos a criar, com caminho, e código) · ✅ Como verificar
   (teste, log, comportamento na tela) · 💥 Quebre de propósito (experimento que reproduz o bug) ·
   🎤 Pergunta de entrevista (com link para ../02_perguntas_e_respostas.md).
   Termine com testes automatizados e com passos bônus (variações nível staff).
4. ARQUITETURA.md: a estrutura escolhida e o porquê; o contrato MVVM+MVI com exemplo do próprio
   projeto; possibilidades de arquitetura (small/medium/large/enterprise da imagem, quando migrar
   para multi-módulo, como ficariam os módulos deste projeto); DI (Koin × manual × Hilt); quando
   usar UseCase; alternativas de estado (sealed class × data class com campos) e de efeitos
   (Channel × SharedFlow × estado+ack), com trade-offs.
5. PROMPT.md: este prompt, para eu reutilizar no próximo tema.

QUALIDADE DO CÓDIGO DO GUIA
- Antes de escrever o GUIA, implemente a solução completa numa cópia temporária do esqueleto,
  rode build e testes, e só então copie os trechos para o GUIA. Código do guia que não compila
  é bug seu, não aprendizado meu. Não deixe a solução completa dentro do projeto.
- Kotlin idiomático, imports explícitos nos trechos maiores, CancellationException sempre
  relançada, nada de GlobalScope, estado imutável, update {} para read-modify-write.
- Textos em português do Brasil. Nomes de código em inglês.
- Se algo da teoria estiver desatualizado em relação às versões usadas, diga no guia.
- Valide cada 💥 por mutação: aplique o bug numa cópia, rode, e cole no guia a mensagem real
  (erro, log, número). Se o tema tiver comportamento de runtime (processo, sistema, rede), rode no
  emulador e marque com 🔬 o que foi verificado; o que não deu para reproduzir vira "roteiro" com
  a ressalva explícita.
- Testes com threads reais: desconfie de teste que passa porque o ambiente está ocioso (crie
  disputa) e rode várias vezes para medir flakiness antes de publicar.

AO TERMINAR
- Atualize a seção "Projetos práticos" do README.md da raiz com o link do novo projeto.
- Me diga o que foi criado, o resultado do build/testes e quantos passos tem o guia.
```

---

## Variáveis

| Variável | Exemplo |
|---|---|
| `{{CAMINHO_DO_TEMA}}` | `coroutines/cancelamento_cooperativo` |

## Dicas de uso

- **Um tema por vez.** O prompt pede para ler a teoria inteira e compilar; isso consome contexto.
- **Temas que não são "de tela"** (ex.: `sistema_operacional/watchdog`, `build_e_gradle/convention_plugins`)
  também cabem: o app vira um "laboratório" com uma tela por experimento, ou o projeto ganha módulos
  Gradle extras (convention plugins) e a tela só exibe o resultado. Peça isso explicitamente.
- **Temas de DI** (`injecao_de_dependencia/*`) são a exceção à regra do Koin: lá o ponto é construir
  o container ou estudar Hilt. Diga no prompt qual DI usar.
- Se quiser **menos ajuda**, acrescente: "Não mostre o código completo dos passos X a Y, só a assinatura
  e os testes que devem passar."
