# GOTCHAS: armadilhas já resolvidas

> Lido pelo assistente antes de começar (PROMPT §1) e **atualizado** ao terminar cada lab (PROMPT §4, fase 6).
> Formato: sintoma → causa → solução. Só o que vale para qualquer máquina; caminhos, AVDs e o que é desta máquina vão em `AMBIENTE_LOCAL.md`.

---

## Build (AGP 9 / Gradle 9)

- **`compileSdk` 37 falha no `checkAarMetadata` com Compose BOM 2026.12** → use `compileSdk { version = release(37) { minorApiLevel = 1 } }`.
- **AGP 9 já tem Kotlin embutido.** Aplicar `org.jetbrains.kotlin.android` quebra o build. Só `compose-compiler` e `kotlin-serialization`.
- **Gradle 9 falha `testDebugUnitTest` se existem fontes de teste sem nenhum `@Test`** → o esqueleto tem `AppContainerTest`; mantenha pelo menos um teste.
- **Projeto existente com Kotlin antigo (ex.: template com 2.2.x) não compila com as bibliotecas atuais**: `Module was compiled with an incompatible version of Kotlin. The binary version of its metadata is 2.4.0, expected version is 2.2.0` (kotlinx-serialization 1.13 e Navigation 3 trazem `kotlin-stdlib` 2.4). Suba `kotlin` no catálogo (2.5.0) e registre a mudança na ARQUITETURA do lab.
- Pelo terminal, sem `local.properties` nem `ANDROID_HOME`, o build falha com "SDK location not found". O Studio cria o arquivo; `scripts/novo_projeto.sh` também, se achar o SDK (`ANDROID_HOME` ou caminho padrão).
- **Arquivo de estabilidade do Compose não entra na chave do `compileDebugKotlin` (Kotlin 2.5 / AGP 9.5)**: mudar o conteúdo de `stabilityConfigurationFiles`, ou tirar a linha, deixa a tarefa UP-TO-DATE; com as saídas apagadas, ela volta FROM-CACHE com bytecode da configuração antiga (o teste passa errado). Caminho com erro de digitação dá só `w: Stability configuration file not found`. → declare o arquivo como entrada: `tasks.withType<org.jetbrains.kotlin.gradle.tasks.KotlinCompile>().configureEach { inputs.files(composeCompiler.stabilityConfigurationFiles).withPathSensitivity(PathSensitivity.RELATIVE).withPropertyName("composeStabilityConfigurationFiles") }`.
- **Relatórios do compilador do Compose (`reportsDestination`) são sobrescritos pela compilação de teste**: depois de `testDebugUnitTest`, `app-classes.txt`/`app-composables.txt` listam só classes de teste (o `module.json` fica separado por variante). Para ler os do app: `--rerun-tasks :app:compileReleaseKotlin` (ou Debug) sozinho.
- **Kotlin 2.5 não tem mais `featureFlags` StrongSkipping/IntrinsicRemember** (só `OptimizeNonSkippingGroups` e `PausableComposition`): strong skipping não se desliga.
- **Nome de teste entre crases não aceita `;`** (nem `.`, `/`, `:`, `<`, `>`, `[`, `]` na JVM): `Name contains illegal characters`. Use ` - ` para separar as partes do nome.
- **Room 3 (`androidx.room3`) com KSP:** o `build.gradle.kts` da raiz criado pelo `novo_projeto.sh` não declara o KSP; acrescente `alias(libs.plugins.ksp) apply false` ao lado dos outros plugins. Nos testes da JVM, o `BundledSQLiteDriver` precisa de `testImplementation("androidx.sqlite:sqlite-bundled-jvm")`, que traz o SQLite nativo do computador. Com isso o Room roda de verdade no `testDebugUnitTest`, com o mesmo SQLite do aparelho, FTS5 incluído (lab `system_design/whatsapp`).
- **Copiar um projeto Android com `.gradle/` para outra pasta (scratchpad, cópia de solução) dá `BUILD SUCCESSFUL` com 0 testes:** o *configuration cache* copiado aponta para a pasta original. Copie sempre sem `.gradle`, `build`, `app/build` e `.kotlin` (`rsync -a --exclude /.gradle --exclude /build --exclude /app/build --exclude /.kotlin`), e desconfie de "exit 0, 0 testes".

## Coroutines e Flow

- **`distinctUntilChanged()` em `StateFlow` é erro de compilação** (deprecated com nível ERROR: `StateFlow` já é distinto).
- **`advanceUntilIdle()` não roda tarefas do `backgroundScope`** até o fim. Escritores que precisam terminar no teste vão num `launch` comum, não no `backgroundScope`. Quando o `backgroundScope` faz o papel de um escopo de app (o que se testa é justamente o trabalho de fundo), avance com `runCurrent()` e `advanceTimeBy()`, que rodam as tarefas de fundo.
- **Turbine + `stateIn(scope, …, inicial)`**: o primeiro `awaitItem()` é o valor **inicial**, antes do `combine`/`map` emitir. Consuma-o explicitamente.
- **`limitedParallelism(1)` serializa, mas não fixa a thread**: só troca de thread sob disputa do pool. Teste que prova isso precisa de carga artificial no `Dispatchers.IO`.
- Testes com threads reais: um ambiente ocioso esconde condições de corrida. Crie disputa e rode o teste várias vezes antes de publicar.
- **`InvalidationTracker.createFlow(...)` (Room 3) registra o observador de forma assíncrona:** um teste que grava logo depois de começar a coletar perde a invalidação e espera para sempre (*timeout*). Use `createFlow("tabela", emitInitialState = true)` e espere o primeiro item (ex.: um `CompletableDeferred`) antes de escrever.
- **ViewModel criado num inicializador de campo do teste** nasce antes de a `MainDispatcherRule` trocar o `Dispatchers.Main`: o `viewModelScope` fica com o Main de verdade. Crie o ViewModel dentro do teste (ou num `@Before`).

## Compose / Material 3

- `Slider(value = …)` do M3 está deprecated na BOM 2026.12 → nos labs, use chips (`ChoiceRow`) para escolher valores.
- **Ler `$stable` por reflexão** (`Class.getField("\$stable").getInt(null)`): 0 = estável, 8 = instável/incerto. Desde o Kotlin 2.4, raiz `sealed`/`open`/`abstract` = 8 (o padrão `sealed class UiState` é instável como parâmetro); `ImmutableList<T>` herda a estabilidade de `T`; `LocalDate` e tipos de módulos sem o plugin = 8.
- **Lambda escrito num composable que captura uma classe declarada em OUTRO arquivo é memoizado com `changedInstance` (===)**, mesmo com `$stable = 0`; classe do mesmo arquivo, `String` e primitivos usam `changed`. Efeito: `{ onReact(message.id) }` numa lista com instâncias novas recria o lambda e recompõe a linha. → capture só o id (`val id = message.id`).
- **`key(...)` dentro de `if` num laço** (`for (x in xs) if (cond) key(x) { … } else …`) recria todos os nós a cada mudança: a chave precisa envolver o corpo inteiro da iteração.
- **No bytecode do Kotlin 2.5, o teste de skip é `Composer.shouldExecute(ZI)`**, não `getSkipping()`; a primeira chamada de um composable com parâmetro não nulo é `Intrinsics.checkNotNullParameter` (filtre por `Composer` ao ler com ASM).
- **A política de um `compositionLocalOf` gruda no slot do provedor**: se o MESMO `CompositionLocalProvider` (mesmo lugar no código) passa a fornecer outro local dinâmico, `updatedStateOf` reaproveita o `DynamicValueHolder` anterior, com o `MutableState` (e a política) do primeiro local. Palco que alterna locais: `key(local) { CompositionLocalProvider(…) }`.
- **Palco de "cópia igual"**: o estado de onde sai o valor fornecido também tem política. Com `mutableStateOf(x)` (estrutural), `x = x.copy()` é descartado antes de o provedor vê-lo → `mutableStateOf(x, referentialEqualityPolicy())`.
- **`updateTransition` recompõe o chamador 3 vezes por troca**: inicial, na troca e no **2º quadro** (quando a `Transition` começa a correr); nenhuma no fim. Medido quadro a quadro com `advanceTimeByFrame()` (compose 1.13.1).
- **`Text(color = Color)` recompõe a cada mudança de cor mas não remede** (cor não muda tamanho). Para provar, conte layouts com um `LayoutModifierNode` de elemento comparável (ver Robolectric abaixo).
- Classes `enum` não têm campo `$stable` (`NoSuchFieldException` na reflexão): são estáveis por definição.
- **Lista de chat com `LazyColumn(reverseLayout = true)`:** `Arrangement.spacedBy(4.dp)` **sem alinhamento** cola as poucas bolhas no **topo** da tela; use `spacedBy(4.dp, Alignment.Bottom)`. E a lista mantém a posição pela `key` do primeiro item visível: a mensagem nova entra no índice 0, **abaixo** da tela (com o teclado aberto, ela some). Role de propósito com um `LaunchedEffect(idDaMaisNova)`: sempre, se a mensagem é minha; se é de outro, só quando o usuário estava no fim. Uma página grande que chega de uma vez tira o índice visível do fim, por isso o botão "↓" (lab `system_design/whatsapp`, 🔬 no emulador).
- **`PagingSource` por cursor (keyset): `getRefreshKey` ingênuo.** Recarregar "da âncora para trás" deixa as mais novas fora da janela, e a lista pula para a mais antiga a cada mensagem nova. Devolver `null` volta ao topo, e quem lia o histórico perde a posição. Recarregue a partir de **meia página antes** da âncora; perto do fim, das mais novas.
- **Lista vazia esconde a instabilidade de `List` numa demonstração de recomposição:** `emptyList().sortedBy { }` devolve a mesma instância vazia, então "ordenar na composição" não recompõe o filho e o contador fica em 1 (no Drilling Lab, 1 no emulador × 11 com duas ordens). Comece telas e testes de recomposição com dados parecidos com os reais, e mantenha um teste do caso vazio para documentar a armadilha.

## Koin

- **`viewModelOf(::X)`/`factoryOf` resolvem TODOS os parâmetros do construtor, inclusive os que têm default** (ex.: `io: CoroutineDispatcher = Dispatchers.IO`) → `NoDefinitionFoundException` ao abrir a tela. Use `viewModel { X(get(), get()) }`.
- **Robolectric + `startKoin` no `Application`** → `KoinApplicationAlreadyStartedException` a partir do segundo teste. Anote os testes com `@Config(application = Application::class)`.
- Workers: `Configuration.Provider` + `KoinWorkerFactory()` + `workerOf(::X)` **e** remover o inicializador do WorkManager do manifest; sem a remoção não há crash, só `NoSuchMethodException` no log e trabalho `FAILED`.

## Robolectric

- **`Bitmap.compress` de verdade na JVM** exige `@GraphicsMode(GraphicsMode.Mode.NATIVE)`. Imagem de teste para compressão precisa parecer foto (ruído por pixel): blocos de cor lisa alinhados à grade 8×8 do JPEG comprimem melhor no original do que reduzidos, e o teste "ficou menor" falha.

- **Robolectric 4.18 com toolchain JDK 17** → o SDK 36 exige Java 21. Crie `app/src/test/resources/robolectric.properties` com `sdk=35`.
- Precisa de `testOptions.unitTests.isIncludeAndroidResources = true`.
- **Não há Android Keystore de verdade.** Esconda a chave atrás de uma interface e use uma em memória nos testes. Cuidado: o `AndroidKeysetManager` do Tink não falha sem Keystore; ele grava a chave **em claro** e os testes passam.

## Testes de UI do Compose na JVM (Robolectric)

- Dependências: `testImplementation(platform(compose.bom))`, `testImplementation(ui-test-junit4)`, `debugImplementation(ui-test-manifest)`, `testImplementation(robolectric)`.
- **`createComposeRule()` do pacote `junit4` está deprecated na BOM 2026.12** → use `androidx.compose.ui.test.junit4.v2.createComposeRule`. Em BOMs anteriores (ex.: 2026.02, de projetos existentes) o pacote `v2` não existe (`Unresolved reference 'v2'`): use o `createComposeRule` clássico.
- **Limites de um nó com `clickable` são os do próprio `clickable`**, não os da cadeia inteira: `assertWidthIsEqualTo` num alvo com `padding` antes do `clickable` mede só o conteúdo. Para geometria, ponha a `testTag` num contêiner (palco) de tamanho fixo.
- **Contar recomposições:** `SideEffect { state.intValue++ }` num `@Composable` marcado com **`@NonRestartableComposable`**; sem a anotação o rastreador é "skippable" e o contador fica em 1. Leia o número em **outro** escopo (senão o medido recompõe em loop). Um `Box` inline divide o escopo de quem o contém: meça uma função separada.
- Tempo controlado: `rule.mainClock.autoAdvance = false` + `advanceTimeBy(ms)`. Mudou um estado **fora** da composição (`restart++` no corpo do teste)? Chame `rule.waitForIdle()` **antes** de `advanceTimeBy`: a notificação do snapshot passa pelo looper do Robolectric, e na ordem inversa a recomposição só acontece no avanço seguinte. `runOnIdle {}` sozinho não resolve.
- **A fase de desenho só roda quando alguém pede pixels:** `@GraphicsMode(GraphicsMode.Mode.NATIVE)` + `onNodeWithTag(..).captureToImage()` (cada captura = um frame). Sem isso, contadores de draw ficam em 0.
- `performScrollTo()` não acha item de lista/grade preguiçosa ainda não composto → `onNode(hasScrollToKeyAction()).performScrollToKey(key)`.
- Finders usam a árvore **mesclada** (`useUnmergedTree = false`): um `Text` igual a um chip de filtro dá "found 2 nodes"; um nó escondido por `clearAndSetSemantics` ainda existe com `useUnmergedTree = true`.
- `positionChange()` já devolve `Offset.Zero` para mudanças consumidas: remover a checagem `isConsumed` não quebra o teste. Para mostrar o bug, leia o delta cru (`position - previousPosition`).

- **Snapshots numa JVM pura (sem Robolectric)**: escritas no snapshot global só geram notificações com `Snapshot.sendApplyNotifications()`; um `Recomposer` próprio (`BroadcastFrameClock` + `Dispatchers.Unconfined`) só recompõe depois dela e de `sendFrame`.
- **`mainClock.autoAdvance = false` + escrita de estado no corpo do teste**: a recomposição não acontece com `advanceTimeBy` → escreva dentro de `rule.runOnUiThread { x = …; Snapshot.sendApplyNotifications() }`. Sem isso, o teste de `rememberUpdatedState` "prova" um bug que o app não tem.
- **Testar callback velho em efeito**: o lambda precisa capturar um VALOR (`val v = version; { log(v) }`). Lendo um `var by mutableStateOf` dentro do lambda, ele lê o estado atual e nunca fica velho.
- **Geometria de animação: `getBoundsInRoot()` é o retângulo VISÍVEL.** Ele vem recortado pelo clip dos ancestrais (o `clip = true` do `expandIn`/`expandVertically`, o `SizeTransform(clip = true)` do `AnimatedContent`) e transformado pela escala. Um conteúdo cortado parece "colado" no topo do clip, e um deslocado para fora do clip vira um retângulo vazio. Para a posição real, use `fetchSemanticsNode().positionInRoot` (sem recorte, com escala). `fetchSemanticsNode().size` ignora a escala e o clip: para a altura visível de um `AnimatedVisibility` entrando, use `getBoundsInRoot()`.
- **Medir um deslocamento sob `scaleIn()`**: na primeira frame da transição, a escala é 0, e `positionInRoot.x` é o **centro** do nó mais o deslocamento inicial. Compare com o centro em repouso. Somar `size/2` à posição em frames seguintes erra, porque `size` não considera a escala.
- **A animação começa 1–2 frames depois da escrita de estado** (com `mainClock.autoAdvance = false`). "Metade de 600 ms" mede ~54–66 de 120. Dê folga de ~8 dp nas asserções de meio de animação e use `tween(…, easing = LinearEasing)`: o padrão dos blocos de transição é `spring`, sem duração fixa.
- **Transições não são estáveis como valor**: `expandVertically() != expandVertically()` e `slideInHorizontally() != slideInHorizontally()` (guardam uma lambda criada a cada chamada). Só fade, scale e veil se comparam por valor. Não use uma transição como chave de `remember`/`LaunchedEffect`, nem em `assertEquals`.
- **`@Config(qualifiers = "mdpi")`/`"xxhdpi"`** no método de teste muda a densidade do Robolectric. É assim que se prova que um valor em px depende da tela.
- **Exceção na composição sai do `setContent`/`waitForIdle`**: `assertThrows<ClassCastException> { rule.setContent { … } }` (ou em volta do `waitForIdle()` depois de abrir um `Dialog` por estado) prova um crash de composição na JVM, sem aparelho.
- **`createComposeRule` acha nós em outras janelas**: um `Dialog` do Compose e até uma `ComposeView` dentro de um `ComponentDialog` (diálogo do sistema de Views) entram nas raízes do teste. Dá para provar na JVM até onde os `CompositionLocal` chegam.
- **Scroll determinístico**: `rule.runOnIdle { scrollState.dispatchRawDelta(10f) }` num laço, com um `ScrollState` criado pelo teste, rola sem gesto e sem relógio. Serve para orçamentos de recomposição "por frame".
- **Contador de layout que mente ou trava**: `Modifier.layout { }` criado numa função comum é uma instância nova a cada recomposição de quem chama (o nó é atualizado e a medida invalidada: o contador "inventa" um layout); `state.intValue++` dentro do `measure` LÊ e escreve o mesmo `State` → loop de remedida e o teste **trava** no `setContent`. Faça um `ModifierNodeElement` `data class` com `LayoutModifierNode` e incremente com `Snapshot.withoutReadObservation { … }`.
- **Teste que trava sem saída**: `jps -l` lista os `GradleWorkerMain`; `jstack <pid> | grep <seu.pacote>` mostra a linha parada. Rode suítes novas com um vigia (`( sleep 300; pkill -f GradleWorkerMain -n ) &`) em vez de esperar o timeout da ferramenta.
- **Pixel em vértice de forma genérica sai antisserrilhado** (losango: `0.12, 0.42, 0.76` em vez de `0.08, 0.40, 0.75`). Amostre ~1,5 px para dentro das arestas, não no vértice.
- **Konsist 0.18.1 num teste JVM do módulo `app`**: `Konsist.scopeFromProduction()` acha a raiz sozinho; use `assertTrue(strict = true)` (lista vazia falha: escopo errado não passa em silêncio). A falha lista `Class X file:///…/X.kt:linha`. Rode cada regra também contra um pacote de anti-padrões e exija que ela pegue o caso.
- **Provar que um texto não vai para o estado salvo:** `StateRestorationTester` só mostra que o valor volta. Para ver o que sai do processo, chame `onSaveInstanceState` da activity, serialize o `Bundle` num `Parcel` e procure o texto nos bytes em **UTF-8**; procurar só em UTF-16 dá um falso "não vazou".
- **Testar `WhileSubscribed`:** sem avançar o relógio além do tempo de parada (`advanceTimeBy(10_000)`), a fonte continua ativa e o teste passa com ou sem `replayExpirationMillis`.
- **Konsist: a falha de uma regra é `KoAssertionFailedException`, que não é `AssertionError`**, e a de lista vazia com `strict` é `KoPreconditionFailedException`. No teste do contraexemplo, capture a exceção e confira `was violated` na mensagem. Arquivos não têm `hasNoImport`: use `assertFalse { it.hasImport { … } }`.
- **`captureToImage()` com `createAndroidComposeRule<Activity>()` e `graphicsMode=NATIVE` estoura em `ComposeTimeoutException: Condition still not satisfied after 2000 ms` (`WindowCapture.forceRedraw`).** Para uma imagem de conferência, desenhe a `decorView` num `Canvas`: `Bitmap.createBitmap(v.width, v.height, ARGB_8888)` + `v.draw(Canvas(b))` dentro de `runOnUiThread`.

## Emulador e `adb`

- `uiautomator dump /dev/tty` lê os textos da tela para conferir números sem screenshot (ex.: um contador). Com dois emuladores abertos, `adb -s` precisa do serial; em scripts, exporte `ANDROID_SERIAL`.

- **Botão Stop do Studio = force stop**, que cancela jobs e alarmes. Para simular o low memory killer: `adb shell run-as <pkg> kill -9 <pid>` (API 34+).
- Imagens de emulador arm64 antigas (API 28) podem nunca terminar o boot (ficam `offline`); prefira API 33+.
- **API 33:** `run-as <pkg> kill -9` é negado pelo SELinux (`avc denied sigkill`) → `adb root` + `adb shell kill -9 <pid>`. **Sempre confirme com `adb shell pidof <pkg>`**: um kill que falhou deixa o processo vivo e esconde o bug.
- `adb shell am kill <pkg>` recusa enquanto um job roda.
- **Cached apps freezer:** no API 36, o app é congelado ~60 s depois de ir para a Home. Threads param sem aviso.
- `adb shell cmd jobscheduler run -f <pkg> <id>` força um job; `adb shell dumpsys jobscheduler` mostra namespaces e restrições.

- **Compose `Dialog`/`Popup` reaplicam a `FLAG_SECURE` da própria janela** pelo `securePolicy` (padrão `Inherit`): um `window.addFlags(FLAG_SECURE)` manual é desfeito. Use `DialogProperties(securePolicy = SecureFlagPolicy.SecureOn)`.
- **`importantForAccessibility = NO_HIDE_DESCENDANTS` não esconde o texto de `uiautomator dump`** (que pede nós não importantes). Para provar que um texto não chega à acessibilidade, confira o `AccessibilityNodeInfo` (`createAccessibilityNodeInfo().text`), não a visão compacta.
- **SELinux esconde propriedades do app (API 34+):** `ro.debuggable` (`userdebug_or_eng_prop`) volta vazia para `untrusted_app`, embora `adb shell getprop` mostre `1`. `getprop -Z <prop>` mostra o contexto; o logcat mostra o `avc: denied`. Teste regras de ambiente em duas APIs (ex.: 33 e 36).
- Arquivos de emulador `goldfish`/`qemu` (`/dev/qemu_pipe`…) existem na API 33 e **não** na 36 (virtio). A imagem Google APIs é `dev-keys`, não `test-keys`.
- `adb shell input tap` gera toque de **aparelho virtual** (`deviceId=-1`, `touchMajor=0`); o touchscreen do emulador (`adb emu event mouse X Y`) gera toque de aparelho "real" (`virtual=false`). Use os dois para contrastar humano × robô.
- `adb shell screenrecord` **não** dispara `addScreenRecordingCallback` nem `DisplayManager`; `KEYCODE_SYSRQ` (`adb shell input keyevent 120`) dispara o callback de print (API 34+). `overlay_display_devices` cria um display secundário (e `onDisplayChanged` dispara várias vezes por display). Restaure as `settings` que mexer (`settings delete global overlay_display_devices`).
- **Câmera aberta ou fechada:** `adb shell dumpsys media.camera | grep "Device .* is"` (`Device 1 is open` / `is closed, no client instance`). Com Navigation 3, o `LocalLifecycleOwner` de cada entrada é destruído ao sair da pilha, e o CameraX desvincula sozinho: um `unbind` esquecido só aparece com outro dono (ex.: a Activity).
- **AVD em modo avião** (ícone ✈ na barra de status) → OkHttp falha com `Failed to connect to /10.0.2.2:8080`. `adb shell settings get global airplane_mode_on`; `adb shell cmd connectivity airplane-mode disable|enable`. Restaure o estado original no fim.
- **Emulador fechado no meio de um comando:** `adb -s <serial> …` fica em `- waiting for device -` para sempre e trava a cadeia de comandos. Em sessões longas, confira `adb devices` antes de cada bloco ou use `timeout`. Se o emulador foi fechado por alguém, não o religue sem perguntar.
- **Emulador compartilhado:** se outro trabalho (ex.: macrobenchmark) usa o mesmo emulador, ele toma o primeiro plano e o seu app "fecha". Use outro emulador e `ANDROID_SERIAL`.
- **`uiautomator dump` só lista os nós visíveis**: o texto de um `LogPanel` abaixo da dobra de uma `Column` rolável não aparece. Role antes com `adb shell input swipe <x> <y1> <x> <y2> 300` e faça o dump de novo.
- **`uiautomator dump` falha em silêncio com a tela em atividade** (animação, contador subindo) e deixa o XML **anterior** no lugar: o script lê números velhos. Apague o arquivo antes (`adb shell rm -f /sdcard/ui.xml`), repita o dump até ele existir, e só então leia.
- **Aparelho físico apaga a tela** (`dumpsys power` → `Dozing`; screenshot preto, toques ignorados): `adb shell input keyevent KEYCODE_WAKEUP` no começo de cada script (sem bloqueio de tela, basta isso). Use o aparelho só com permissão do usuário e restaure o que mudar.
- **Movimento reduzido:** `adb shell settings put global animator_duration_scale 0` faz toda animação do Compose terminar no primeiro frame. O valor padrão é `null` (não `1`): anote o `get` antes e restaure com `settings delete global animator_duration_scale`.
- **`./gradlew installDebug` instala em TODOS os aparelhos conectados** quando `ANDROID_SERIAL` não está no ambiente do comando. Cada chamada da ferramenta de shell é um processo novo: exporte `ANDROID_SERIAL` **no mesmo comando** do `installDebug` (senão o app vai parar no aparelho físico que você não deveria usar).
- **Servidor em memória reiniciado:** o cursor de sync do app continua lá na frente (ex.: 40), e as caixas novas começam em 1, então o app nunca mais vê nada. Depois de reiniciar o servidor do lab: `adb shell pm clear <pkg>`.
- **Esquema do banco do app sem copiar o arquivo:** `adb shell run-as <pkg> sqlite3 databases/x.db "\"PRAGMA user_version; SELECT type, name FROM sqlite_master;\""`. As aspas escapadas fazem o `adb shell` passar a consulta como um argumento só. O `sqlite3` é o do sistema (3.44.3 no API 36, sem FTS5): lê o esquema de uma tabela FTS5, mas não a consulta.
- Notificações do app pelo terminal: `adb shell dumpsys notification --noredact | grep android.text=` (o texto vem como `android.text=String (…)`). Permissão do Android 13+ sem tocar na tela: `adb shell pm grant <pkg> android.permission.POST_NOTIFICATIONS`.
- `lsof -ti tcp:8080` com o emulador ligado lista também o `netsimd` do emulador, que está conectado ao servidor. Para saber quem **escuta** na porta: `lsof -ti tcp:8080 -sTCP:LISTEN`.
- **`adb shell input text` longo é assíncrono:** a tela recebe o texto aos poucos, e um toque logo depois grava o valor cortado. Espere alguns segundos e confira o campo com `uiautomator dump` antes de confirmar.
- **Procurar um segredo no heap:** `am dumpheap -g <pkg> /data/local/tmp/h.hprof` (o `-g` força a coleta), `adb pull` e `grep -oa`. Meça sempre o caso em que o segredo **deve** aparecer: zero nos dois estados quer dizer roteiro errado.
- **Simular backup e restauração do sistema sem nuvem:** `bmgr enable true`, `bmgr transport com.android.localtransport/.LocalTransport`, `bmgr backupnow <pkg>`, `adb uninstall`, `adb install`: a restauração é automática. Anote antes `bmgr enabled` e `bmgr list transports` para devolver como estava.
- **Falha do Keystore com DataStore depende da contagem:** 1 operação falha e o DataStore relê; 2 falham e o `ReplaceFileCorruptionHandler` grava o vazio; 3 falham e a gravação do vazio também falha. Um falso que falha "sempre" não mostra a perda de dados.
- **PIN no emulador:** `adb shell locksettings set-pin 1234` e, no fim, `locksettings clear --old 1234`. Anote antes `locksettings get-disabled`.

**Câmera e leitor de QR code**
- **Mostrar uma imagem à câmera do emulador:** `-camera-back imagefile:/caminho/x.png`. O arquivo é relido a cada abertura da câmera: troque-o sem reiniciar. Só aparece um pedaço da imagem, com o centro deslocado (no Pixel Tablet em paisagem, um QR de 300 px num PNG de 1280×960 ficou inteiro em x=205, y=330). Antes de culpar o leitor, grave o quadro num arquivo e olhe.
- **`screencap` sai preto com `FLAG_SECURE`.** Para ver a tela mesmo assim: `adb emu screenrecord screenshot <pasta>`, que captura pelo lado do computador.
- **A câmera demora de 1 a 1,5 s para fechar** depois do `unbind`. Repita a consulta ao `dumpsys media.camera` por alguns segundos antes de concluir que ela ficou aberta. O histórico do `dumpsys` também tem linhas `is open`: procure `Device N is closed`.
- **`uses-feature` da câmera:** pedir `CAMERA` exige `android.hardware.camera`. Declarar `android.hardware.camera.any` como opcional **não** desfaz isso. Confira com `aapt2 dump badging app.apk | grep feature`; o `PackageManager` do Robolectric não mostra a exigência implícita.
- **`ImageProxy` falsa (CameraX 1.7):** a interface é Java, mas herda de interfaces Kotlin. `width`, `height`, `format`, `cropRect`, `rowStride` e `buffer` são propriedades; `getPlanes()`, `getImageInfo()`, `getImage()` e `setCropRect()` são funções.
- **ML Kit põe `INTERNET` no manifesto do app.** Um teste com `getPackageInfo(GET_PERMISSIONS)` no Robolectric lê o manifesto mesclado e pega isso.
- **O teclado do emulador cobre o botão e o `input tap` cai nele em silêncio:** depois de digitar num campo, o "Comprar" ficou sob o IME e o toque digitou uma letra (a medição parecia "a compra sumiu"). Esconda com `input keyevent 4` **só** depois de confirmar o teclado aberto (`dumpsys input_method | grep mInputShown=true`): sem teclado, o mesmo BACK sai da tela. Leia as coordenadas de novo depois.
- **Dois toques em menos de 300 ms pelo `adb`:** dois `input tap` na mesma `adb shell 'input tap …; input tap …'` saem com ~45 ms de intervalo; em comandos `adb` separados, 150 a 300 ms. Para reproduzir debounce ou toque duplo, use a mesma chamada.

## Rust / JNI no app

- Build: `cargo-ndk` (`cargo ndk -t arm64-v8a -o <dir> build --release`) numa tarefa Gradle cujo `outDir` entra por `variant.sources.jniLibs?.addGeneratedSourceDirectory`. Uma segunda tarefa compila o crate para o **computador** (`.dylib`/`.so`), e os testes JVM recebem `-Djava.library.path`: o Kotlin testa o Rust real, sem aparelho.
- **Configuration cache:** um lambda de provider que lê variável do script (`rustAbis.flatMap` dentro de `map {}`) dá "cannot serialize Gradle script object references". Monte listas fora do lambda; o NDK entra como propriedade `@get:Internal` (`androidComponents.sdkComponents.ndkDirectory`).
- `ndk { abiFilters += listOf("arm64-v8a") }` igual às ABIs que o cargo compila; senão um aparelho x86_64 instala o APK e quebra no `loadLibrary`.
- **`RegisterNatives` no `JNI_OnLoad`** em vez de `Java_pacote_Classe_metodo`: o `.so` exporta só `JNI_OnLoad`. Mas se **uma** classe registrada não existir, o `loadLibrary` falha com `NoClassDefFoundError` e todo o núcleo para: num GUIA incremental, a classe Kotlin e a linha de registro entram no mesmo passo.
- `external fun` em `object` precisa de `@JvmStatic` para casar com a assinatura registrada como estática.
- Helpers de ponte `pub` (não `pub(crate)`) evitam `dead_code` no esqueleto, quando ainda nenhum módulo os usa.
- `trim-paths` ainda é instável (Cargo 1.99): para tirar `/Users/<você>` das mensagens de pânico do `.so`, passe `RUSTFLAGS=--remap-path-prefix=<home>=~` pelo `environment` da tarefa Gradle.
- O linker do NDK já liga RELRO completo e `BIND_NOW`, e um `cdylib` só exporta os `#[no_mangle]`: version script e `-z relro -z now` são redundantes. Meça com `llvm-nm -D`, `llvm-readelf -d`, `llvm-strings` do NDK.
- `TextView.setText(CharSequence)` cria `String` (`stringOrSpannedString`); `setText(char[], 0, n)` guarda o array (`CharWrapper`). Teste pela identidade do array.

## Rede (OkHttp 5)

- **`mockwebserver3`**: `MockResponse` é imutável → `MockResponse.Builder().code(500).headersDelay(5, TimeUnit.SECONDS).build()`; `RecordedRequest.body` é `ByteString?` (`.utf8()`); `takeRequest(2, TimeUnit.SECONDS)` não trava o teste para sempre.
- Teste de cancelamento de chamada HTTP: use `runBlocking` + `Dispatchers.IO` (tempo **real**) e um servidor que segura a resposta; meça o `cancelAndJoin()`.

## Medições

- Números de emulador são **relativos**: sempre diga aparelho/API junto do número.
- Para comparar versões, mantenha a mesma build e os mesmos dados; mude uma variável por vez.

## Shell (zsh, padrão no macOS)

- zsh **não** divide variáveis em palavras: `R="--a x --b y"; cmd $R` passa um argumento só. Use `${=R}` (ou um array). O mesmo vale para listas de `--exclude` em `diff`/`rsync`.
- Scripts que montam muitos argumentos repetidos (`--versao p0=… --versao p1=…`): escreva um script `bash` com array (`V+=(--versao "p$i=…")` e `"${V[@]}"`), em vez de lutar com a divisão de palavras do zsh.
- Heredoc com crases ou `$`: use `<<'EOF'` (com aspas), senão o shell executa o que está entre crases.

- Mutação feita com `python -c "…"` no bash: `"\\n"` dentro de aspas duplas chega errado ao Python e o código mutado não compila. Escreva cada mutação num arquivo `.py` (`<<'EOF'`) e rode-o.
- `guia.py`: o texto novo do `@@edit` é um *replacement* do `re.sub`: aceita `\n`, `\t`, `\\` e octal (`\174` = `|`), mas **não** `\x7c`. Como `" | "` separa os campos do marcador, codifique o `|` do código (`str | None`, `a || b`) como `\174`. Para arquivos que evoluem com diffs pequenos, gerar os `@@edit` de um `diff` entre snapshots (e mostrar o `diff` no GUIA) evita repetir o arquivo inteiro e o `--comparar` prova o resultado.
- `guia.py` **`@@edit` e espaços**: a regex é `<!-- @@edit (.+?) \| (.+?) \| (.*?) @@ -->`, então o separador `" | "` come **um** espaço do texto novo (`|      entry<Y>` vira 5 espaços de recuo) e um texto novo **vazio** precisa de dois espaços (`|  @@ -->`); com um só o marcador não casa, a edição não acontece e o comentário sai cru no GUIA. Capture o recuo (`| ^(\s*)entry<X> … | \1entry<Y> …`). A cópia de trabalho é apagada no fim: para ver a diferença, aplique os `@@edit` com essa regex e `re.subn(…, flags=re.M)` num script.
- `guia.py reproduzir --dir-trabalho DIR`: `DIR` precisa existir (`FileNotFoundError` do `mkdtemp`); `mkdir -p` antes. O `--comparar` também acusa os documentos do lab (`GUIA.md`, …) já escritos no esqueleto como "só na cópia": é esperado, o que importa é o código. E `.gitkeep` do esqueleto também conta: ponha os mesmos na solução.
- `guia.py reproduzir --comparar` acusa `__pycache__`, `.ruff_cache`, `.pytest_cache` como "só na cópia": rode com `PYTHONDONTWRITEBYTECODE=1`, `ruff --no-cache` e `pytest -p no:cacheprovider` (e limpe a solução antes).
- `guia.py --junit` conta `<testcase`: `pytest --junitxml=build/test-results/py.xml`. Go e Rust: `--contar go` (com `go test -v` no `--cmd`) ou `--contar cargo`, que leem a saída do comando (antes de 12/2026 era preciso converter `go test -json` num XML).
- `guia.py` antes de 12/2026 juntava linhas em branco repetidas **também dentro dos blocos de código**: o Python do GUIA perdia as duas linhas entre definições e deixava de bater com o `ruff format`. Corrigido (a compactação só vale fora dos blocos). Passo inserido depois de publicado: `## Passo 12b` é aceito (sufixo de letra; `--passos 12b`), sem renumerar âncoras e links.
- Dependência nova no meio do GUIA (`go get`, `uv add`): o `reproduzir` não roda a ferramenta. Mostre o comando e o trecho do `go.mod`/`pyproject` ao leitor, e aplique `go.mod`/`go.sum` (ou `uv.lock`) com `@@edit` **ocultos**, gerados do diff entre as snapshots.
- Solução apagada e o GUIA precisa de mais um passo: o GUIA publicado + o esqueleto reconstroem as snapshots (blocos inteiros por caminho e os `diff` "(o que muda)" aplicados em ordem). Rode `ruff format` nas snapshots Python se o GUIA antigo perdeu linhas em branco, confira `gerar` contra o GUIA publicado (ignorando linhas em branco) e só então altere.
- `guia.py`: o rótulo de raiz é **uma letra só** (`@@BT …@@` não é marcador). Num lab com dois lados, uma raiz só (`--raiz R=`) com caminhos completos (`@@R backend/src/… @p3@@`) resolve, e o rótulo do bloco já sai com o caminho a partir de `03_projeto_pratico/`, como o `PROMPT_BACKEND` pede.

## Backend (qualquer stack)

- Vetores binários compartilhados (`contrato/fixtures/*.json` com hex) lidos pelos testes de **todos** os lados são o teste de contrato da cripto. Gere-os uma vez com um lado e confira com os outros dois.
- Go: `go test` guarda resultado em cache; para medir/reproduzir, `-count=1`. O detector de corridas (`-race`) faz parte de "teste verde" nos labs.
- Go 1.22+: o `ServeMux` aceita método e curinga (`"POST /v1/x/{id}"`, `r.PathValue("id")`); não precisa de roteador externo para um lab.
- `go run` sobe um binário filho: matar o `go run` nem sempre mata o servidor. Para parar: `pkill -f '<caminho>/exe/server'` ou rode `go build -o bin/server ./cmd/server && ./bin/server`.
- Estado global (mapa + mutex no pacote, como nas fontes do TOTP) compartilha dados entre testes. Crie o servidor por construtor (`Routes(deps)`) e um store novo por teste.

- OpenAPI em YAML: `summary:` ou `description:` sem aspas contendo `: ` (ex.: `"filtros (lang:, type:)"`) quebra o *scanner* (`mapping values are not allowed here`). Ponha aspas e valide o arquivo nos testes (`yaml.safe_load`).
- Ferramentas que leem `git diff --name-status`: o git detecta renomeação por padrão (`R100 a b`, três campos) e, sem `-z`, cita caminhos com acento e quebra os com espaço em `strings.Fields`. Use `-z --no-renames` (renomeação vira `D` + `A`).
- Testes que rodam `git` de verdade: isole a configuração do desenvolvedor (`GIT_CONFIG_GLOBAL` temporário ou `/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_AUTHOR_*`/`GIT_COMMITTER_*`), senão hooks, assinatura de commit e `init.defaultBranch` locais mudam o resultado. Teste que instala hooks **globais** precisa disso obrigatoriamente.
- Repositório git não é "pasta com `.git` diretório": em worktrees e submódulos `.git` é um arquivo. Use `git rev-parse --show-toplevel` (e `--git-common-dir` para achar os hooks).
- Teste de concorrência que só audita o estado **final** pode passar com o bug: no Geo Lab, o motorista "em duas células" (migração sem atomicidade) se cura sozinho na migração seguinte, e as duas mutações passaram com `exit 0`. Audite **durante** a corrida: `CyclicBarrier` por rodada com a auditoria na ação da barreira (todas as threads paradas) e, quando cada thread é dona de uma chave, autoverificação logo depois da própria escrita. Com isso, 3 de 3 rodadas pegaram cada mutação.
- Mecanismo que compensa falhas (expansão de raio, retry, fallback) mascara bugs nos 💥: com a busca lendo só a célula central, o teste da fronteira **passou**, porque achou 0, dobrou o raio e a célula maior englobou o motorista. Teste o componente com a compensação desligada (`expand = false`) e deixe a compensação num teste próprio.
- Fake de servidor em teste que decide falhar por um campo do payload (ex.: o `seq`) faz a mutação falhar pelo motivo errado quando ela muda esse campo. Decida a falha pelo número da chamada (`failOn(call = 2)`).

- **TUI em Go (Bubble Tea):** a v2 mudou o caminho do módulo para `charm.land/bubbletea/v2` (e `charm.land/lipgloss/v2`). As fontes e os tutoriais usam a v1 (`github.com/charmbracelet/bubbletea`, `tea.KeyMsg`, `View() string`); na v2 é `tea.KeyPressMsg` (`k.String()` → `"ctrl+c"`, `"esc"`, `"enter"`), `View() tea.View` com o campo `AltScreen`, e `tea.PasteMsg`. O `teatest` v2 só tem pseudo-versões em `x/exp`: teste chamando `Update` direto (um laço roda cada `Cmd` e entrega a mensagem).
- TUI que faz HTTP: um contexto **por pergunta** passado à requisição, envio ao canal com `select` em `ctx.Done()` e um `id` em cada mensagem. Teste o cancelamento **no servidor** (`httptest` que espera `r.Context().Done()`), não só o estado da tela. Para capturar telas reais: Python `pty` + `pyte` (`uv run --no-project --with pyte python drive.py`) renderiza o que o terminal mostraria.
- `kb ask … | less` não pode abrir a tela: só use a TUI quando entrada **e** saída são terminal (`golang.org/x/term.IsTerminal`), e mantenha o modo texto para pipes, scripts e testes.

## Backend Python (FastAPI, SQLite)

- Starlette 1.x: o `TestClient` importa `httpx2` primeiro (só cai para `httpx` se faltar). Ponha `httpx2` nas dependências de desenvolvimento e use o mesmo pacote nos adaptadores HTTP, para não carregar duas bibliotecas.
- `tree-sitter-language-pack` 2.x não tem mais `get_parser` (o que tutoriais e fontes usam). Use as gramáticas oficiais avulsas (`tree-sitter-kotlin`, `-go`, `-rust`, `-python`) com `tree_sitter.Parser(tree_sitter.Language(mod.language()))`.
- `sqlite3.connect(..., autocommit=False)` (Python 3.12+) **não** é o modo legado: mantém uma transação sempre aberta, e até `PRAGMA journal_mode=WAL` falha com `cannot change into wal mode from within a transaction`. Deixe o padrão (`LEGACY_TRANSACTION_CONTROL`) e escreva `BEGIN`/`COMMIT` explícitos.
- SQLite em WAL com várias threads: uma conexão **por thread** (a transação é da conexão; compartilhada = leitura suja). Transação que lê e depois escreve com `BEGIN` (deferred) falha com `database is locked` (`SQLITE_BUSY_SNAPSHOT`) **sem** esperar o `busy_timeout`: escritores usam `BEGIN IMMEDIATE`.
- Uma requisição que faz vários `SELECT` em *autocommit* (ex.: KNN, FTS e carga de metadados) vê commits diferentes do escritor: `KeyError`/500 esporádico só sob carga. Envolva a leitura num snapshot (`BEGIN` … `COMMIT`).
- FastAPI/Starlette: o *handler* de `Exception` roda no `ServerErrorMiddleware`, **fora** dos middlewares do usuário; um `ContextVar` com o `request_id` já foi resetado ali. Grave o id também em `scope["state"]` e leia de `request.state` no handler.
- `ruff format` com `target-version` py314+ reescreve `except (A, B):` como `except A, B:` (PEP 758), que não roda em Python mais antigo. Mantenha `requires-python` e o `target-version` do ruff coerentes.
- `StreamingResponse` com gerador síncrono: a geração só avança quando o cliente lê, e para quando ele desconecta. Não materialize a resposta (`list(...)`) antes de devolver.

## Mobile + backend

- No emulador, `localhost` é o próprio emulador: o host é **`10.0.2.2`**, que chega ao **loopback** do computador. Um servidor em `127.0.0.1` basta (verificado no lab `security_sdk`); `0.0.0.0` só para aparelho físico na rede (ou `adb reverse tcp:8080 tcp:8080` e `localhost`, que serve para aparelho por USB).
- Porta do servidor ocupada na máquina: parametrize os dois lados (`make run ADDR=127.0.0.1:8087` e `-PapiBaseUrl=http://10.0.2.2:8087/` lido por `providers.gradleProperty` para o `BuildConfig`).
- Android 9+ bloqueia HTTP sem TLS: `network_security_config` com `cleartextTrafficPermitted` **só** para `10.0.2.2`/`localhost`, e **só** no source set `debug`.
- Relógio do emulador × do host podem divergir (snapshot restaurado volta no tempo): em temas com tempo (TOTP, expiração), compare `adb shell date` com `date` antes de culpar o código.
- Núcleo Kotlin/JVM compartilhado pelo servidor e pelo app (geohash, distâncias): `includeBuild("../geo-core")` no `settings.gradle.kts` dos dois lados e `implementation("dev.handson.geolab:geo-core")`. Funcionou com AGP 9.5 e Ktor 3.6 sem ajuste, e evita a divergência clássica (a caixa com 111.320 m/° de um lado, a Haversine com 6.371 km do outro).
- Fixtures do contrato lidas pelos testes dos dois lados: passe o diretório por `systemProperty("contrato.dir", rootDir.resolve("../contrato").absolutePath)` (no Android, em `testOptions.unitTests.all { … }`) e leia com um helper `Contract` em cada lado. O app testa o repositório com o MockWebServer respondendo o **conteúdo** da fixture que o servidor produz.
- **`android.database.SQLException` sem mensagem nos testes da JVM:** a classe vem do stub do `android.jar` (com `isReturnDefaultValues`), e o texto do SQLite se perde (ex.: `unterminated string` de um `MATCH` com `"` sozinho, que só aparece no `sqlite3` do computador ou no aparelho). Teste o tipo da exceção, não a mensagem.
- **`@Fts5(contentEntity = …)` do Room 3 gera gatilhos em qualquer UPDATE** da tabela de conteúdo: cada mudança de status reindexa o texto. 1.000 updates de status escreveram 5.086 linhas com os gatilhos gerados × 1.000 com `AFTER UPDATE OF body`. Para controlar os gatilhos, crie a tabela FTS5 e os gatilhos em SQL (callback `onCreate` + migração com `rebuild`), sem a entidade `@Fts5`.
- **WorkManager com backoff próprio na fila:** um Worker que devolve `Result.retry()` quando ainda há itens prontos entrega o controle ao backoff do WorkManager (dezenas de segundos para cima). No lab do WhatsApp, a Outbox ficou parada 2 minutos com 403 itens. Se há item pronto, drene de novo; se não, agende um trabalho novo para a hora do próximo e devolva `success()`. Recibos numa fila separada dos envios: na mesma fila FIFO, uma enxurrada de recibos fica na frente da mensagem que o usuário digita. Só o teste ponta a ponta no emulador achou os dois.

## Backend JVM (Spring Boot 4, Kotlin, Docker com limites)

- Kotlin 2.5: `-Xannotation-default-target=param-property` (que templates de Spring ainda trazem) já é o padrão e gera aviso de flag redundante; com `allWarningsAsErrors`, o build quebra. Tire a flag.
- Spring Boot 4 = Jackson 3: pacotes `tools.jackson.*` (as anotações continuam em `com.fasterxml.jackson.annotation`), `ObjectMapper` imutável (`JsonMapper.builder()…build()`), exceções não checadas (`JacksonException`). Tutoriais com `com.fasterxml.jackson.databind` não compilam. Iterar um `ArrayNode` com `map { }` do Kotlin não compilou no lab: o que funcionou foi `(0 until node.size()).map { node[it] }`.
- Spring Framework 7: `jsonPath`/`content().json(…, strict)` ficou *deprecated*; use `content().json(expected, JsonCompareMode.STRICT)` (com `allWarningsAsErrors` vira erro).
- O BOM do Spring Boot via plugin de *dependency management* pode rebaixar o Kotlin do projeto. Em lab multi-módulo, prefira `implementation(platform("org.springframework.boot:spring-boot-dependencies:<v>"))` e o plugin do Boot só no módulo da API.
- O script de partida do plugin `application` do Gradle (`build/install/x/bin/x`, `./gradlew run`) também lê `JAVA_OPTS`: um `export JAVA_OPTS="-Xmx48m"` pensado para a API derruba o gerador de carga com OOM. Rode as ferramentas com `env -u JAVA_OPTS` ou use `<APP>_OPTS`.
- JVM em contêiner pequeno: com pouca memória o heap máximo vem de **`MinRAMPercentage`** (50%), e `-XX:MaxRAMPercentage` é ignorado (160 MB → heap de 80 MB mesmo pedindo 75%). Com menos de 2 CPUs ou ~1,8 GB, o GC ergonômico é Serial. Confira com `java -XX:+PrintFlagsFinal -version | grep -E 'MaxHeapSize|Use.*GC '` **dentro** do contêiner; para limites apertados, `-Xmx` explícito.
- Contêiner que some com código 137 e sem log: `docker inspect -f '{{.State.OOMKilled}}'`. O processo passou do cgroup (heap + nativo), não houve `OutOfMemoryError`. Spring Boot + Tomcat gasta ~90–100 MB fora do heap: meça com `-XX:NativeMemoryTracking=summary` + `jcmd 1 VM.native_memory summary` (valores em KB ou bytes, conforme `scale=`).
- Code cache pequeno (`-XX:ReservedCodeCacheSize=16m`) no JDK 20+: GCs completos `Pause Full (CodeCache GC Threshold)` durante a carga (sem *sweeper*, o código é descarregado por GC). 32 MB resolveu. `-XX:-UseCodeCacheFlushing` faz o code cache crescer até o OOMKilled.
- AOT cache (JDK 24+, `-XX:AOTCacheOutput=app.aot` no treino, `-XX:AOTCache=app.aot` em produção) não funciona com o *fat jar* do Spring Boot: extraia antes (`java -Djarmode=tools -jar app.jar extract --destination x`) e treine com o mesmo classpath, a mesma JVM e a mesma arquitetura da imagem final (o treino roda no `Dockerfile`).
- JFR na API em contêiner, gravando num diretório montado do host: `Unable to complete I/O operation when dumping recording` e arquivo `.jfr` vazio (causa não isolada). O que funcionou: perfilar a mesma API no host com `-XX:ActiveProcessorCount=1` e o mesmo heap.
- Docker Desktop (macOS) não monta pastas de `/private/tmp` (ou `/tmp`) nos contêineres (o volume aparece vazio): saídas de k6 e dados montados ficam sob `$HOME`.
- k6/ferramenta em contêiner acessando o host: no macOS `host.docker.internal` costuma resolver, mas não é garantido (Linux nunca); sem resolver, o k6 registra 100% de erros e um p99 de **0 ms**, que parece ótimo. Passe `--add-host=host.docker.internal:host-gateway` e confira `http_req_failed` antes de olhar latência.
- Teste de carga: *timeout* do cliente **não** cancela o trabalho no servidor (Tomcat só percebe ao escrever a resposta). Depois de sobrecarregar uma versão lenta, a API segue com CPU alta e memória crescendo por minutos: reinicie (`docker compose down`) entre medições, ou o próximo número herda a fila.
- Medindo p99 em Docker Desktop: meça o **piso** primeiro (nginx devolvendo JSON fixo com os mesmos limites; ~2 ms no macOS). Gerador no host passa pelo encaminhamento de porta e dá números maiores que o k6 dentro da VM: compare sempre com o mesmo gerador.

## Backend JVM (Ktor 3) e Kotlin 2.5

- Kotlin 2.5 com `allWarningsAsErrors`: `when (val s = ref.get())` sobre um `AtomicReference<Sealed>` quebra o build (*'when' subject of type 'State!' can be null in Java*). Tipe a variável: `when (val s: State = ref.get())`.
- Ktor com tarefa de fundo (faxina de TTL num `launch` do `Application`): torne o intervalo um parâmetro do grafo e desligue-o nos testes (`reaperIntervalMs = 0`), que avançam um `ManualClock` e chamam a faxina à mão. Senão, a corrotina de fundo roda junto com o teste e o resultado depende do tempo real.
- Placeholder `501` no esqueleto do servidor: um `respondNotImplemented(passo)` que responde problem+json com `"passo": N` e `detail` apontando o GUIA. O arquivo que liga as rotas (`AppGraph.kt`) fica separado do `Application.kt` (fixo), para cada passo trocar placeholders num arquivo só e o `guia.py` versioná-lo com `@pN`.

## Labs de software (Go, Java, Kotlin, Rust, KMP, CMP)

- **Tempo varia, contador não.** O mesmo `instrumentos 1000 --seed 42` mediu de 77 µs a 340 µs no Kotlin entre execuções seguidas (e a ordem entre as linguagens mudou de uma rodada para outra), enquanto `comparisons 252248` foi igual nas quatro. Compare algoritmos por contadores; tempo só com várias rodadas e a mesma máquina, e diferença menor que o espalhamento não é diferença.
- `go run ./cmd/lab x` sai com `1` (e imprime `exit status 3`) quando o programa sai com outro código: para conferir o código de saída real, `go build -o bin/lab ./cmd/lab && ./bin/lab x`. JVM: `make install` → `build/install/lab/bin/lab`.
- Kotlin não aceita literal hexadecimal de ponto flutuante (`0x1.0p-53`, válido em Java e Go): `LEADING_WHITESPACE_REQUIRED`. Use `x.toDouble() / (1L shl 53)`.
- Java/Kotlin: `String.format("%.3f", …)` usa o locale da máquina (pt-BR → vírgula decimal) e a saída deixa de bater com a das outras linguagens e com o GUIA. Use `Locale.ROOT`.
- Gradle 9 com JUnit Jupiter: declare `testRuntimeOnly("org.junit.platform:junit-platform-launcher")` junto do BOM (`org.junit:junit-bom`); sem ele o `test` não acha o *launcher*.
- Gradle rodando no JDK 26 imprime `WARNING: A restricted method in java.lang.System has been called … native-platform`: é do próprio Gradle, inofensivo. Filtre (`grep -v '^WARNING'`) ao guardar saídas para o GUIA.
- `Random(seed)` da plataforma (Kotlin, Java, `math/rand`) não gera a mesma sequência entre linguagens nem entre versões: instâncias e testes dos labs usam o `Rng` (SplitMix64) do kit, que tem os mesmos vetores de teste nas quatro.
- Rust: `cargo test` mede e roda em *debug*; `measure` e tabelas de crescimento sempre com `--release` (`make bench`).
- `claude --add-dir` aceita vários valores e engole o texto que vier depois: no `novo_lab.py` o pedido vai **antes** das opções.
- Juiz local no macOS: o sistema de arquivos não distingue caixa, então `os.path.isfile("main.kt")` acha `Main.kt` e a pasta parece ter duas soluções. Compare com `os.listdir` (o `juiz.py` já faz isso).
- `kotlinc` leva ~4 s para compilar um `Main.kt` de 10 linhas (o `juiz.py` só recompila quando a fonte muda). O tempo do juiz local inclui a partida da JVM (0,05–0,3 s por caso): compare versões com ele, mas não o trate como o tempo do juiz online.
- Soluções de juiz em Go dentro de `problemas/<pasta>/main.go` fazem parte do módulo do lab: entram em `go vet ./...`, `gofmt -l .` e `go test ./...` (como pacote sem testes). Mantenha-as formatadas; Rust (`main.rs`) e JVM ficam fora do build do lab.
- KMP: `commonMain` não tem `String.format`, `System.nanoTime` nem `PrintStream`. O esqueleto usa `formatNanos` (aritmética inteira, o mesmo texto em todo alvo), `TimeSource.Monotonic` e `Out`/`BufferOut`. Código copiado do esqueleto Kotlin (JVM) precisa dessa troca antes de compilar em iOS e Wasm.
- KMP: o `:core` de Kotlin puro testa Wasm com `wasmJs { nodejs() }`, e o Gradle baixa o Node: não precisa de navegador. O `:shared` do CMP usa `browser()`, e o `wasmJsBrowserTest` precisa de um Chrome instalado. O `:shared` também precisa de `binaries.executable()`, senão a task `checkComposeUiTestConfigurationForWasmJs` falha (CMP-4906).
- CMP 1.13 + `allWarningsAsErrors`: `ListItem(headlineContent = …)` está *deprecated* (a nova assinatura recebe o título como *lambda* final) e `androidx.compose.ui.test.runComposeUiTest` também (use `androidx.compose.ui.test.v2.runComposeUiTest`). Os dois viram erro de compilação. O esqueleto desenha a linha da lista com `Row`, que não depende dessa API.
- CMP: um teste de UI em `jvmTest` que cria um `ViewModel` falha com `Dispatchers.Main was accessed when the platform dispatcher was absent`, porque o `viewModelScope` usa `Main`. Ponha `kotlinx-coroutines-swing` nas dependências do `jvmTest` (como no `desktopApp`). Nos testes de ViewModel em `commonTest`, use `Dispatchers.setMain`.
- CMP: o *scheme* do `iosApp` fica em `xcuserdata/` (ignorado pelo git, e o `novo_software.sh` não copia). Sem abrir o Xcode, compile com `xcodebuild -project iosApp/iosApp.xcodeproj -target iosApp -sdk iphonesimulator -arch arm64 CODE_SIGNING_ALLOWED=NO SYMROOT=$PWD/build/xcode build` e instale com `xcrun simctl install/launch` (*bundle id* `dev.handson.<algolab>.<AlgoLab>`).
- CMP: o `kotlin-js-store/wasm/yarn.lock` vai no esqueleto, o que torna reproduzíveis as dependências npm dos testes Web. Depois de subir Kotlin ou Compose, rode `./gradlew kotlinWasmUpgradeYarnLock` se o build reclamar do *lock*.
- KMP/CMP: o `guia.py` não copia o `local.properties`. Exporte `ANDROID_HOME` antes do `reproduzir`, senão os alvos Android não acham o SDK.
- CMP: teste de ViewModel em `commonTest` com coletores no `backgroundScope` e `Dispatchers.resetMain()` num `finally` dentro do `runTest` passa na JVM, no iOS e no Wasm, mas falha no Android host com `DispatchException: Coroutine dispatcher Dispatchers.Main threw an exception`. O `backgroundScope` é cancelado **depois** do corpo, e o cancelamento ainda despacha no `viewModelScope`, já com o Main real (que não existe no Android host). Use `@BeforeTest fun setUp() = Dispatchers.setMain(StandardTestDispatcher())` e `@AfterTest fun tearDown() = Dispatchers.resetMain()`. O `runTest` herda o *scheduler* desse Main.
- CMP/KMP: o binário de teste do simulador iOS é *debug* e lento. Um `ExperimentsTest` que roda cada experimento com os argumentos padrão levou 77 s no `iosSimulatorArm64Test` (2 s na JVM). Passe argumentos pequenos aos experimentos pesados no teste de fumaça (ex.: `arena -- 20`) e deixe os números completos para a CLI.
- CMP: ViewModel com o tempo de vida de uma **sessão** (não da tela nem da Activity): crie um `ViewModelStore` por sessão, obtenha o VM com `ViewModelProvider.create(store, viewModelFactory { initializer { … } })[Vm::class]` e chame `store.clear()` no fim da sessão. O `viewModelScope` é cancelado e `onCleared` roda, em todos os alvos.
- Flow: para medir quantas assinaturas um `stateIn`/`shareIn` faz no *upstream*, use o `subscriptionCount` do `MutableStateFlow` que alimenta o fluxo (no teste: `catalog.subscriptionCount.value`). Não precisa de um *wrapper* que conte coletas.
- CMP Web: um *screenshot* com Chrome *headless* (`--headless=new --screenshot`) de um app Compose/Wasm mostra só "This application requires WebGL2". Acrescente `--use-angle=swiftshader --enable-unsafe-swiftshader` e `--virtual-time-budget=20000` para dar tempo de carregar o Wasm. Sirva o `wasmJsBrowserDistribution` com `python3 -m http.server` (o `file://` não carrega o `.wasm`).
- Teste de arquitetura caseiro (lendo os `import` dos `.kt`): exclua os *source sets* de teste (`*Test/`) e liste as exceções no próprio teste com o motivo. No hub de jogos, a primeira execução já achou o `experiments/` importando o motor do jogo, uma exceção legítima, que ficou documentada.
- KMP/CMP: rodar tudo num comando só (`allTests` + testes Android + `wasmJsBrowserDistribution` + `assembleDebug`) derrubou o daemon do Gradle uma vez ("daemon disappeared", sem erro no log). Em partes passou, e depois o `make test-all` também. Se acontecer, rode `./gradlew --stop` e separe por alvo.
- CLI dos esqueletos: a coluna de status tinha largura fixa de 7 (`%-7s`), e `passo 10` (8 caracteres) desalinhava a lista a partir do décimo passo. Corrigido nos esqueletos Kotlin, Java, Rust, KMP e CMP; o Go usa `tabwriter` e já alinhava. Num lab gerado antes da correção, calcule a largura pelo maior status.
- Gradle `application`: o `./gradlew :app:run` roda com o diretório de trabalho no **módulo** (`app/`), não na raiz, e caminhos como `testdata/x.txt` não são achados. No `app/build.gradle.kts`: `val projectRoot: File = rootDir` e `tasks.named<JavaExec>("run") { workingDir = projectRoot }`. O `val` fora da *lambda* é necessário com o *configuration cache*.
- Matando o `./gradlew` (Ctrl-C ou `kill`) de um teste que não termina, o **worker** de teste continua rodando e consumindo CPU. Procure com `ps aux | grep 'Gradle Test Executor'` e mate só esse processo.
- Busca exponencial em teste (DLX, backtracking): um caso que "deveria levar 1 s" pode levar horas se a ordem das colunas mudar. No DLX Lab, o problema de Scott com as peças antes das casas e a escolha `FIRST` não terminou em 10 min (o artigo estima ~2×10¹² nós). Calibre cada instância com a CLI antes de pô-la num teste, e deixe as de ~1 s fora do `build` (no experimento).
- Oráculo em Python para sudoku: o backtracking com MRV por casa travou no 16×16 do UVa 1309. O Algoritmo X com dicionários de conjuntos (a forma das fontes) resolve em ~14 s, bom para o estresse com instâncias menores. Gere os casos de estresse em tamanho que o oráculo aguenta (N ∈ {2, 3}) e deixe o 16×16 só nos testes fixos.
- Amostras copiadas de páginas HTML (HDU) vêm com CRLF. O `juiz.py` compara por tokens e passa, mas um `diff` direto acusa todas as linhas. Normalize com `tr -d '\r'` ao salvar os testes.
- Gerador "com solução plantada" em teste de propriedade: meça quanto ele muda de fato. No DLX Lab, problemas pequenos já tinham solução em 78% dos casos sem plantar (89% plantando). Trave a contagem num teste (semente fixa), em vez de afirmar que "sem plantar quase nenhum caso tem solução".
- Regra de fonte "faça na ordem X" (ex.: o `uncover` de baixo para cima, no artigo do Knuth): valide com uma mutação antes de escrever que é obrigatória. A mutação passou em todos os testes, e um teste exaustivo mostrou que restaurar numa lista duplamente ligada funciona tanto em LIFO quanto em FIFO. O que precisa ser pilha é a ordem entre operações.
- Simulador (máquina de Turing, VM) com uma sobrecarga "de conveniência" sem orçamento (`run(input)` com `Long.MAX_VALUE`): o 💥 que cria um laço infinito não falha o teste, ele estoura a memória minutos depois (a fita cresce). Dê à sobrecarga um orçamento padrão finito (o Compute Lab usa 10⁷ passos) e o teste falha com `RUNNING` em segundos.
- 💥 numa VM em que a memória não carregada vale 0 = halt: um desvio errado (ex.: `JL F, 00` no lugar de `JR F`) cai num halt e a execução termina "limpa". Se o teste só confere `HALT`, a mutação passa. Confira o RESULTADO, gravado pelo próprio programa na memória, não só que ele parou.
- Enumerador com orçamento (castor ocupado, busca com limite de passos): o orçamento muda a resposta SEM aviso. No Compute Lab, `castor 4 100` responde S(4) = 97, e só com orçamento ≥ 107 sai o valor certo. Calibre o orçamento contra um valor conhecido e documente-o junto do número.
- Gerador aleatório com parâmetro impossível (k-SAT com k variáveis distintas e k > n) entra em laço infinito, e o worker do Gradle fica rodando depois do Ctrl-C. Valide os parâmetros no gerador e faça o teste de propriedade sortear só combinações válidas.
- Simulação de circuitos com atraso unitário e realimentação: ligar com tudo em 0 faz o latch SR (NORs cruzadas e simétricas) oscilar para sempre. O toggle precisa de uma entrada de reset, e o teste deve conferir a oscilação de propósito (`settle` lança "não estabiliza"). Numa CPU de portas, as linhas de NÍVEL (mux, operação da ULA) têm de ficar ligadas durante o pulso de escrita, senão o registrador grava a saída de um mux que acabou de mudar.
- Co-simulação CPU × VM: a E/S precisa ter a mesma semântica nas duas, até nos cantos (uma BUSCA de instrução no endereço de E/S também consome entrada?). Decida, escreva no Javadoc das duas, e só então rode o passo travado.
- Problemas de juiz com várias respostas certas (2-SAT, código de Gray, caminhos): o `juiz.py` compara tokens, então o `.out` tem UMA resposta canônica, descrita no `FORMATO.md` da pasta. Avise no `04_problemas.md` que uma solução certa com outra escolha dá WA local, ou escreva um verificador.
- `guia.py` com arquivos fora de `src/` (instâncias em `testdata/`, soluções de juiz em `problemas/`): use uma raiz vazia, `--raiz R=`, e marcadores `@@R testdata/x.asm@@`. O rótulo sai a partir da raiz do projeto, e o `reproduzir` copia o arquivo também.
- `guia.py` com três builds Gradle independentes (núcleo, servidor, app): raízes vazias (`--raiz M= --raiz T=`, marcadores com o caminho a partir de `03_projeto_pratico/`), `--cmd '(cd geo-core && ./gradlew test -q) && (cd backend && ./gradlew test -q) && (cd android && ./gradlew :app:assembleDebug :app:testDebugUnitTest -q)'` e `--junit '**/build/test-results/**/*.xml'`. A contagem é a soma dos três lados. O GUIA anuncia a de cada lado.
- `@@edit` que insere um import: `^(import a\.b\.HomeScreen)$ | \1\nimport a.b.SimulatorRoute` (o `re.subn` interpreta `\n` na substituição). Deixe os imports da solução em ordem alfabética, para cada passo inserir o seu no lugar certo e o `--comparar` dar idêntico. Para apagar uma linha: `^import a\.b\.LabPlaceholder\n |  @@` (substituição vazia).
- No `reproduzir` de um lab Java, `lint` é alvo do Makefile (`compileJava compileTestJava` com `-Werror`), não task do Gradle: `--cmd 'make -s lint >/dev/null && ./gradlew test -q'`. Com `./gradlew lint`, todos os passos saem `exit=1` com os testes verdes.
- Livro com código impresso que contradiz o texto (ex.: o `TuringMachine.java` do Sedgewick move a cabeça antes de ler): implemente pelo TEXTO, rode os exemplos do livro nas duas versões, e transforme a do código impresso no 💥. Os exemplos do livro dizem qual é a semântica certa.
- ReDoS com `java.util.regex` no JDK ≥ 9: o exemplo clássico `(a|aa)*b` **não** explode, porque o motor memoriza laços de grupo. Para mostrar o retrocesso exponencial, use uma repetição limitada com alternativas iguais, `(?:a|a){1,40}b` contra `"a"×n` (no Algs Lab: n = 22 levou 84 ms contra 0,14 ms da AFN, ~4× a cada 2 caracteres). Meça antes de escrever o número na teoria.
- Lab em duas linguagens com `testdata/` e `problemas/` comuns na raiz de `03_projeto_pratico/`: a CLI roda de dentro de `java/` ou `kotlin/` e lê `../testdata/`; o alvo `juiz` dos Makefiles de cada linguagem precisa de `cd ..` antes do `juiz.py`, e o `juiz.py estresse` roda o gerador e o oráculo **dentro da pasta do problema** (`../../java/build/install/lab/bin/lab …`).
- Usar o lab como gerador e oráculo do `juiz.py estresse` exige uma saída sem cabeçalho, contadores e tempo: o Algs Lab acrescentou `--raw` ao `Cli` do esqueleto (com teste no `CliTest`). Sem isso, o estresse compara o cabeçalho `▶ juiz (seed=42)` e dá WA em todos os casos.
- Auxiliar de teste compartilhado entre passos (ex.: um `strD(Iterable<DirectedEdge>)` dentro do `MstTest` do passo 13, usado pelo teste do passo 14): a solução completa compila, mas o `reproduzir` falha no passo 13 com `cannot find symbol`. Rode um ensaio do `reproduzir` (com um modelo só de marcadores, gerado da tabela passo → arquivos) **antes** de escrever o texto do GUIA, e mova o auxiliar para o teste do passo que o usa.
- Runner de mutações com Gradle: os XML de JUnit de execuções anteriores ficam em `build/test-results/test/`, e somar todos conta testes de outra mutação. Leia só `TEST-<pacote>.<Classe>.xml` da classe da mutação. E `while (false)` em Java é erro de compilação (*unreachable statement*): para "desligar" um laço, use uma condição que o compilador não dobra (`&& keys.length < 0`).
- Antes de transformar "o jeito ingênuo" num 💥, confira com o teste que ele é mesmo um bug. No Algs Lab, "na detecção de ciclo em grafo não dirigido, ignorar sempre a aresta para o pai" passou em todos os testes: a aresta paralela u–v é vista também do lado de u. Trocou-se a mutação (BFS marcando ao desenfileirar) e o caso virou uma nota "isto **não** é bug" no GUIA.
- Livro com saídas impressas (traces, componentes, distâncias): rode o código do próprio livro e compare. No *Algorithms* 4ª ed., ~30 saídas e afirmações não batem (ordem das `Bag`s, 3 caminhos aumentantes em vez de 4, `5 to 3 (0.62)` com caminho que soma 0.61, `isDAG` invertido, bits da trie do Huffman). O lab segue o que o código produz, o teste fixa esse valor e a §8 da teoria registra cada divergência.
- GUIA grande demais para um arquivo (no Algs Lab, ~19.000 linhas): o `guia.py reproduzir` precisa de **um** modelo cortado em `## Passo N`, então não divida o modelo. Gere o `GUIA.md` inteiro, valide com o `reproduzir`, e só depois divida o arquivo gerado: o índice (convenções, progresso, sumário, passo 0, checklist final) fica em `GUIA.md` e os passos vão para `guia/N_parte.md`. Reescreva os links (`../` ganha um nível; os passos de outra parte ganham o arquivo) fora dos blocos de código e confira que o texto de cada passo ficou idêntico. Os checkboxes de progresso ficam num lugar só, o índice.

## Labs em C (macOS e contêiner Linux)

**Segurança dos labs que criam processos**
- **`fork` que falha devolve −1, e `kill(-1, SIGKILL)` encerra todos os programas do usuário.** Confira o pid antes de qualquer `kill` (`ASSERT(pid > 0)` no teste; sair, no experimento) e nunca guarde o −1 numa estrutura. Achado em 3 labs do *Extreme C* na revisão, com todos os testes verdes: procure com `grep -rn 'kill('`.
- Recursão ou espera sem fim num processo neto sobrevive ao limite de tempo do teste. Ponha `alarm(3)` no filho.
- Asserção que falha dentro de um processo criado por `fork` imprime o erro, mas não reprova o teste: devolva o resultado pelo código de saída e confira no pai.
- Nomes de shm e semáforo: com `getpid()`, e apagados antes do primeiro `ASSERT`. O macOS não permite listá-los, e o que sobra fica até o reinício. `sem_open` com `O_CREAT|O_EXCL` sem `sem_unlink` falha na segunda execução.

**Build**
- O `make` 3.81 do macOS compara datas com 1 s de resolução: em passos rápidos, `rm -rf build` antes de cada um (`--cmd 'rm -rf build && make -s lint test'` no `guia.py`); em teste, escolha as datas com `utimes`.
- `make` chamado dentro de um teste herda `MAKEFLAGS` e `MAKELEVEL`: use `MAKEFLAGS= make …` ou `unsetenv`. O `make -j` também deixa descritores abertos: não suponha que o primeiro `pipe()` devolve 3 e 4.
- `make linux CMD='…'`: escreva `$$` para um `$`, e não use aspas simples dentro. Roteiro longo vai num alvo do `lab.mk`.
- O colima só monta a `$HOME`: projeto em outra pasta entra no contêiner por `tar` (é o que o `make linux` faz).
- `foo.c` e `foo.cpp` na mesma pasta geram o mesmo `foo.o`. No `lab.mk`, gere `foo.cpp.o`.
- Imagem extra de um lab: no `lab.mk`, `override IMAGE := handson-c-capNN:1`, com um pré-requisito em `linux-image` que constrói a base antes.
- Mudar opções no `lab.mk` não recompila os `.o`: `make clean`.
- gcc `-O2` (`make bench` no Linux) dá avisos que o `-O1` não dá, e o `-Werror` quebra só o bench: rode cada experimento uma vez assim.
- `strncpy` com tamanho constante não compila no gcc (`-Wstringop-truncation`) e passa no clang.
- gcc 14 com `-std=c23` define `__STDC_VERSION__` = 202000L: teste com `> 201710L`.
- `__GLIBC__` só existe depois de incluir um cabeçalho da libc. Sem ele, o `#ifdef` dá falso e os testes viram `SKIP` em silêncio.
- macOS: `DYLD_LIBRARY_PATH` some ao passar por `/bin/sh`. Defina-a na própria linha do comando.
- macOS × Linux na ligação: o clang da Apple usa `-fcommon` e aceita `int x` repetido; `cc -shared` no macOS recusa símbolo indefinido (`-Wl,-undefined,dynamic_lookup`), e no Linux só com `-Wl,-z,defs`.

**Sanitizers**
- O clang da Apple não tem LeakSanitizer: vazamento só aparece com `make linux CMD="make -s asan"`.
- `stack-use-after-return` no macOS: `ASAN_OPTIONS=detect_stack_use_after_return=1` e `-O0` (com `-O1` a função some por *inlining*). Sob ASan, `&local` pode cair numa pilha falsa: use `__builtin_frame_address(0)` para saber em que pilha se está.
- TSan do gcc no contêiner: `unexpected memory mapping` em parte das execuções. O alvo `tsan` do esqueleto já usa `setarch -R`.
- TSan do macOS não acusa inversão da ordem de travas; o do gcc acusa. Lab com mais de um mutex precisa do Linux. Nenhum dos dois vê corrida entre **processos**.
- TSan + `pthread_exit` em `main` trava para sempre: `SKIP` sob TSan.
- `strace` + ASan: `ASAN_OPTIONS=detect_leaks=0`. seccomp + ASan: libere `SYS_sigaltstack`.
- `open_memstream` sem `free` em teste só falha no LeakSanitizer do Linux.

**Testes e medições**
- Teste que exige que uma corrida real **apareça** falha no contêiner de 2 CPUs. Teste o conjunto de resultados permitidos, e deixe a frequência para o experimento.
- gcc compila `acquire` como `ldar` em arm64, mais forte que o `ldapr` do clang da Apple: bug de ordem de memória pode aparecer só no macOS.
- Propriedade cujo oráculo usa a mesma função do código testado não vê o erro comum aos dois (padding no fim da struct, 2000 casos verdes). Some um caso conferido contra o compilador ou à mão.
- `while` × `if` em volta de `cond_wait`: o estresse não pega. Um `broadcast` repetido sem mudar o estado pega sempre.
- `kill -9` ao acaso quase nunca cai na região crítica: injete o ponto de falha.
- Um `fork` com texto pendente no stdio duplica a saída: `fflush(NULL)` antes.
- O otimizador apaga `malloc`/`free` sem uso e `memset` que ninguém lê: em experimento, passe por `volatile`.
- `ulimit -s` dentro do `make` 3.81 do macOS é 64 MiB, e no terminal, 8 MiB.

**Diferenças entre macOS e Linux**
- macOS não tem `sem_init`, `pthread_barrier_t`, mutex robusto, `mq_*` nem `pthread_condattr_setclock`; `ftruncate` numa região de `shm_open` só funciona uma vez.
- macOS: o socket do `accept` herda `O_NONBLOCK`; no Linux, não. `connect` numa porta com `bind` e sem `listen` espera ~7 s: para testar "ninguém atende", feche o socket antes.
- macOS: `ar crs` descarta em silêncio membros que não são Mach-O (`ar cqS`).
- `mbrtowc` da glibc aceita valores acima de U+10FFFF: não serve de oráculo de UTF-8 nesse canto.

**Muitos labs de uma vez (agentes em paralelo)**
- Cada agente com a sua pasta de temporários. Dois usaram `/tmp/x`, e um apagou o do outro.
- Entregue a todos o mesmo piloto completo, as mesmas ferramentas de validação e a lista de fronteiras entre capítulos. Revalide por fora: o relatório de um agente dizia que não havia NDK na máquina, e o NDK desmentiu uma frase da teoria.

## Backend Go com frameworks, Redis, Postgres e carga (colima)

- **go-redis v9: o prazo do `context` não chega ao socket por padrão.** Um Redis que aceita a conexão e não responde segura a chamada até o `ReadTimeout` (1,003 s no Encurtador Lab, com `context.WithTimeout(50ms)`). → `redis.Options{ContextTimeoutEnabled: true}` (69 ms). Teste com um servidor TCP que aceita e não responde, não com o Redis parado (aí a conexão falha rápido e esconde o problema).
- **colima só monta a `$HOME`** (como o Docker Desktop com `/private/tmp`): Compose rodado do scratchpad monta volumes vazios. Rode os experimentos de uma cópia sob a `$HOME` (`rsync -a --delete $S/sol/ ~/<lab>-work/ --exclude resultados`) e apague-a no fim.
- **Postgres 18+ (imagem oficial):** o volume vai em `/var/lib/postgresql` (o `PGDATA` agora tem a versão no caminho). Montar o antigo `/var/lib/postgresql/data` faz o contêiner recusar subir.
- **Redis 8 tem Bloom/Cuckoo nativos** (`BF.RESERVE/BF.ADD/BF.EXISTS`): não precisa do Redis Stack. O `miniredis` não implementa `BF.*`: o teste do Bloom compartilhado é de integração.
- **`rand.Seed` não faz nada desde o Go 1.24** (e o `go vet` não acusa). Fontes que "semeiam o gerador" estão desatualizadas; para provar, compare duas sequências após `Seed(1)`.
- **Fiber (fasthttp): strings do `Ctx` apontam para o buffer reciclado, e o `-race` NÃO acusa.** Guardar `c.Params()`/`c.Get()`/`c.Referer()` num cache, fila ou goroutine corrompe em silêncio (34–40 de 40 valores trocados, 0 `DATA RACE`). O teste que pega: N requisições concorrentes com valores distintos, conferindo o que foi guardado. → `strings.Clone` no que escapa ou `Immutable: true`.
- **Echo v5: o erro do `middleware.BodyLimit` não é `*echo.HTTPError`.** `errors.As(err, &he)` falha e o 413 vira 500. → teste pela interface `echo.HTTPStatusCoder`. E o `c.Bind` exige `Content-Type: application/json` (sem ele, 400): benchmarks e `curl` precisam do cabeçalho.
- **Gin confia em todos os proxies até `SetTrustedProxies`**, e o `c.ClientIP()` lê o `X-Forwarded-For` de qualquer cliente: rate limit por IP furado (201 em vez de 429). O `middleware.RealIP` do chi faz o mesmo.
- **Molde da rota no middleware:** no chi, `chi.RouteContext(r.Context()).RoutePattern()` só está completo **depois** de `next` (antes, vazio ou parcial); no Fiber, `c.FullPath()` no middleware devolve o do middleware: use `c.Endpoint()` (nil sem rota). Sem isso, o rótulo da métrica vira o caminho (cardinalidade).
- **Fiber: `app.Shutdown()` em teste espera conexões *keep-alive*** (4–5 s intermitentes). → `ShutdownWithTimeout(time.Second)`.
- **`hash/maphash` tem semente por processo:** não serve para escolher shard (cada réplica manda a mesma chave para um nó diferente). Para hashing consistente, FNV-1a + finalizador splitmix64; trave o dono de uma chave fixa num teste.
- **`GOMAXPROCS` respeita o limite de CPU do cgroup (Go 1.25+), `GOMEMLIMIT` não**: defina ~80% do limite. E ele só ajuda com lixo: memória viva (conexões, cache sem teto) dá OOMKilled igual. `docker inspect -f '{{.State.OOMKilled}}'` confirma.
- **Descarte de carga (503) não protege a memória:** cada conexão do `net/http` custa goroutine + buffers antes do handler. Sob sobrecarga, o gerador abre milhares de conexões: com a tempestade de logs do item seguinte, a API morreu por OOM em ~2 s (512 MiB, 30 mil req/s); sem ela, ainda chegou a 417 MiB. → teto de conexões no listener (semáforo antes do `Accept`; o excedente espera no *backlog* do kernel): 215 MiB.
- **Filtro de Bloom no Redis sem marcador de "pronto":** o Redis reinicia vazio (ou o `allkeys-lru` despeja a chave) e o filtro recriado responde "não existe" para todo link antigo: 91 mil 404 falsos com o Redis no ar. `BF.EXISTS` numa chave inexistente devolve 0, não erro, então o fail-open não dispara. → só recusar com um marcador gravado depois de reconstruir a partir do banco (checagem atômica em Lua), `BF.INSERT NOCREATE` nas criações. E `docker compose up --force-recreate` sem nome de serviço recria **também** o Redis e o Postgres: nos experimentos, recrie só `api lb`.
- **Banco crescendo durante a bateria de carga:** cada rodada cria ~10% de links novos; com 3,6 milhões, tabela + índice passaram do `shared_buffers` e o Postgres teve engasgos intermitentes (`context deadline exceeded` aos milhares), que pareciam "o framework saiu do SLO". Controle o estado entre rodadas (banco do mesmo tamanho, ou recriado) e olhe o log do banco antes de culpar a API.
- **Não logue cada 503/429 de proteção:** sob sobrecarga o log vira o gargalo (tempestade de logs exatamente quando falta CPU). Logue 5xx exceto 503 e lentas; o descarte vai para métricas.
- **`context canceled` (cliente desistiu) mapeado para 500** queima o SLO e polui o log sob carga. → 499 (`client-closed-request`), fora da conta de 5xx.
- **nginx com `cpus: 0.5` é o gargalo antes da API** (0,48 CPU a 15 mil req/s). Para comparar APIs, dê 1 CPU ao nginx ou mire o gerador direto na API (`-target http://api:8080`).
- **O gerador de carga também satura:** com 2 CPUs, ~25–30 mil req/s; acima disso, ele mesmo morreu por OOM (812 MiB com `max-inflight` alto). Dimensione a API para saturar bem abaixo do gerador (1 CPU) e limite as requisições em voo do gerador.
- **Medição no colima: o host é vizinho barulhento.** `go test -race`, mutações ou compilação no host durante a escada derrubaram a capacidade medida pela metade (rodada inteira descartada). Não rode nada pesado durante a carga; aquecimento de 15 s, 3 repetições, mediana.
- **Comando de fundo morre com a chamada da ferramenta:** `docker compose ... &` dentro de uma chamada de shell é morto quando a chamada termina. Use `wait` na mesma chamada ou execute em segundo plano pela própria ferramenta.
