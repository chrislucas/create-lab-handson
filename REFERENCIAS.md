# Laboratórios de referência

> O PROMPT manda ler **pelo menos um** destes projetos antes de escrever (§1). Eles são o padrão de **forma, tom e profundidade**: o novo lab deve ficar no mesmo nível.
> Caminhos relativos à raiz do repositório. Ao criar um lab novo que fique bom, acrescente-o aqui.

| Projeto | Teoria e perguntas | Projeto prático | O que ele exemplifica melhor |
|---|---|---|---|
| WorkManager × JobScheduler × Thread | `trabalho_em_background/workmanager_vs_jobscheduler_vs_thread/01_teoria.md`, `02_perguntas_e_respostas.md` | `trabalho_em_background/workmanager_vs_jobscheduler_vs_thread/03_projeto_pratico/` | **o mais completo**: 4 labs, instrumentos prontos (diário que sobrevive ao processo, servidor falso que conta duplicatas), experimentos com `adb` e emulador (🔬), Robolectric, Koin, guia de 15 passos, discussão extra (`04_*.md`) |
| Backpressure | `flow/backpressure/01_teoria.md`, `02_perguntas_e_respostas.md` | `flow/backpressure/03_projeto_pratico/` | lab de **estratégias comparáveis** (chips alternam a estratégia em runtime) + features com fonte de alta frequência; `domain/engine`; testes com tempo virtual |
| Aviso de desconexão, `callbackFlow` e WebSocket | `flow/callback-flow-aviso-desconexao/01_teoria.md`, `02_perguntas_e_respostas.md` | `flow/callback-flow-aviso-desconexao/03_projeto_pratico/` | lab a partir de uma **conversa com IA**: o código da fonte entra no source set de teste e é medido com **testes de caracterização** antes da correção; **teste de contrato** (classe abstrata) para duas implementações da mesma interface contra `MockWebServer`; sonda de callbacks crus do sistema como instrumento; dublê de rádio sobre o Robolectric |
| StateFlow × SharedFlow | `flow/stateflow_vs_sharedflow/01_teoria.md`, `02_perguntas_e_respostas.md` | `flow/stateflow_vs_sharedflow/android-stateflow-and-sharedflow/03_projeto_pratico/` | **DI manual** (`AppContainer` + `LocalAppContainer`), labs de API pura, desvios conscientes documentados na ARQUITETURA |
| Modifiers do Compose | `jetpack_compose/modifier_labs/01_teoria.md`, `02_perguntas_e_respostas.md` | `jetpack_compose/modifier_labs/03_projeto_pratico/` | **tema de UI sem dados**: 8 labs com instrumentos de medição (contador de recomposições, contador de desenho, sonda de layout); todos os 💥 provados por **testes de UI na JVM** (Robolectric: toque em coordenadas, relógio controlado, `captureToImage`, árvore de semântica); regras puras que preveem o resultado; GUIA validado passo a passo |
| CompositionLocal | `jetpack_compose/composition_local/01_teoria.md`, `02_perguntas_e_respostas.md` | `jetpack_compose/composition_local/03_projeto_pratico/` | **artigo introdutório curto virando lab**: cada afirmação do artigo vira um experimento com a versão do artigo ao lado da correta (padrão do local, `static` "mais rápido", `LocalUser`); orçamentos exatos de recomposição na JVM; fronteiras entre janelas (`Dialog`, `ComponentDialog`) provadas por teste; 🔬 num aparelho físico |
| Blur progressivo e polígonos | `jetpack_compose/progression-blur/01_teoria.md`, `02_perguntas_e_respostas.md` | `jetpack_compose/progression-blur/progressive-blur-lab/` | **o modelo do passo "O menor número de recomposições"** (passo 15): tabela antes/depois por interação e `RecompositionBudgetTest`; testes por pixel em três versões do Android; GUIA que mostra o que muda como diff |
| CompositionLocal avançado (design system) | `jetpack_compose/composition_local_labs/01_teoria.md`, `02_perguntas_e_respostas.md` | `jetpack_compose/composition_local_labs/03_projeto_pratico/` | **conversa longa com IA virando lab, sem repetir o lab vizinho**: um design system construído em versões (`@pN` no GUIA), números quadro a quadro com relógio parado, **pixels** na JVM (borda, RTL, densidade, indicação), cache medido com um `Shape` que conta chamadas, regras Konsist que também rodam contra um pacote de anti-padrões; um achado do emulador (política que gruda no slot) virou teste |
| SDK de segurança bancária | `seguranca/security_sdk/01_teoria.md`, `02_perguntas_e_respostas.md` | `seguranca/security_sdk/03_projeto_pratico/` | **referência de `mobile+backend`** (e de código nativo): três projetos (Android, Rust via JNI, Go) + `contrato/` OpenAPI com **vetores binários lidos pelos testes dos três lados**; o esqueleto do backend devolve `501` apontando o passo; contagem de testes por linguagem em cada passo; 💥 validados por mutação; e2e 🔬 com o servidor local (aceito × negado). GUIA grande (~6.000 linhas): é o teto, não a meta |
| Geohashing (system design) | `arquitetura/system-design/geohashing/01_teoria.md`, `02_perguntas_e_respostas.md` | `arquitetura/system-design/geohashing/03_projeto_pratico/` | **`mobile+backend` todo em Kotlin**: núcleo JVM compartilhado pelo servidor Ktor e pelo app (`includeBuild`), contrato com fixtures lidas pelos dois lados (inclusive vetores gerados por um Redis real), arquivo de composição do servidor versionado por passo (`AppGraph.kt` com `@pN`), testes de concorrência que auditam **durante** a corrida (`CyclicBarrier` por rodada) e Lincheck, 💥 que mostram como uma compensação (expansão de raio) mascara bugs, e2e 🔬 com servidor derrubado e reidratação. `reproduzir` com três builds Gradle e `--comparar` idêntico |
| Mensageiro estilo WhatsApp (system design) | `system_design/whatsapp/01_teoria.md`, `02_perguntas_e_respostas.md` | `system_design/whatsapp/03_projeto_pratico/` | **`mobile+backend` com o banco como assunto**: Room 3 + SQLite embutido rodando de verdade nos testes da JVM (migração com um banco v1 real, FTS5, `EXPLAIN QUERY PLAN`); um robô (a Bia) dentro do app contra o mesmo servidor, em vez de um segundo emulador; painel de caos com `CrashPoint` (matar o processo num ponto do código); 💥 de concorrência no servidor (check-then-act, `seq` com buraco) e de transação no app; **um passo [e2e] que achou um bug que nenhum teste unitário pegou** (Outbox parada em 403 itens) e virou passo com testes; uma raiz só no `guia.py` (`--raiz R=`) com caminhos completos; GUIA de 15 passos (~9.500 linhas), `reproduzir` 8 → 80 testes (servidor 3 → 19, app 5 → 61), cópia idêntica à solução |
| Prop drilling no Compose (lab **dentro de um projeto existente**) | `jetpack_compose/property_drilling/01_teoria.md`, `02_perguntas_e_respostas.md` | `jetpack_compose/property_drilling/avoiding-property-drilling-android-compose/AvoidingPropertyDilling/labs/drillinglab/` | **modo `PROJETO` no Android**: nenhum arquivo do usuário alterado (Activity e manifesto em `src/debug`), o lab reaproveita o ViewModel do usuário e prova defeitos da tela dele com **testes de caracterização**; `SignatureProbe` transforma "assinatura poluída" em número; 18 💥 validados por mutação, regras de CI com contraexemplo |
| Slots tipados no Compose (continuação do anterior) | `jetpack_compose/slots_type_safe/01_teoria.md`, `02_perguntas_e_respostas.md` | `jetpack_compose/slots_type_safe/typed-slots-lab/` | **tema de API em 3 módulos** (`:app`, `:designsystem`, `:lint-rules`): testes que provam que um trecho não compila (`CompileProbe`), regra de lint com teste, ABI vigiada por teste, regras de arquitetura com contraexemplo, e instrumentos reaproveitados de outro lab |
| Performance do Room e do SQLite (lab **dentro de um projeto existente**, o app é o lab) | `performance/performance-room/01_teoria.md`, `02_perguntas_e_respostas.md` | `performance/performance-room/CodelabsComponsePersistentDataRoom/labs/roomstresslab/` | modo `PROJETO` em que **o leitor digita o app inteiro** (17 passos, 267 testes); motor de stress com runners; WAL × TRUNCATE provado por portão na JVM e medido no emulador e no Galaxy S25 (que discordam: 7–18× × 1,8–2,6×); `MigrationTestHelper` na JVM; módulos `:core-database` e `:benchmark`; Konsist com contraexemplos; layout responsivo com Roborazzi; 29 erros da fonte provados |
| Ferramentas de rede (NetTools; lab **dentro de um projeto existente, em outro repositório**) | `01_teoria.md`, `02_perguntas_e_respostas.md` na raiz do repositório `android-ip-subnet-mask-calculator` (fora deste repositório) | `SubnetMaskCalculator/labs/nettoolslab/` no mesmo repositório | modo `PROJETO` com **o app inteiro como lab e a fonte sendo uma conversa de 245 páginas com IA**: 20 passos, 688 testes na JVM, 107 erros e omissões da fonte com página e evidência; código que já era do usuário medido com **teste de caracterização** antes de ser corrigido; features escritas em paralelo e montadas por um script, com `reproduzir --comparar` do guia inteiro; **`java.net` bloqueante × cancelamento** (fechar o socket, contar descritores); regras de arquitetura no Konsist com um 💥 por regra; layout em 3 tamanhos com rolagem e prints do Roborazzi; `VpnService`, multicast e DNS verificados no emulador |
| Busca com debounce | — | `flow/busca_com_debounce/android-debounce-typing-search/03_projeto_pratico/` | feature de produto com rede (Retrofit/OkHttp + MockWebServer), Koin |
| Server-Sent Events | — | `flow/server_sent_events/android-server-sent-event/03_projeto_pratico/` | infraestrutura extra no esqueleto (servidor local em Python) |

**Labs de software** ([`PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md)): a referência é o **DLX Lab** (Dancing Links). Ele fica **fora** deste repositório de estudos, num projeto Gradle que já existia e virou o lab (PROMPT_SOFTWARE §1.4): `/Users/christoffer/Documents/gitlab/others/DancingLinks/DancingLinks`. Leia lá:
- `docs/dlx/`: teoria, perguntas e problemas;
- `labs/dlx/`: GUIA, README e ARQUITETURA.

O que ele exemplifica melhor:
- **Números reproduzidos do artigo da fonte** e travados em testes de contadores (a tabela das N rainhas, os updates de Scott e do 6×10).
- A §8 da teoria registra onde o artigo diverge (o nível 0 do exemplo; o caso X em 33) e onde a regra da fonte é mais forte que o necessário (a ordem do `uncover`).
- **Oráculos:** força bruta + `forAll` com 1000 casos em cada algoritmo. Duas implementações conferidas pelo **mesmo número de nós**.
- **💥 validados por mutação**, inclusive os que **não** quebram nada, mostrados como lição.
- **Projeto existente como lab:** `utils` = biblioteca, `app` = CLI. `PROJETO/docs/<tema>/` e `PROJETO/labs/<tema>/`, com a lista de arquivos alterados no README.
- **Escada de 25 problemas, 5 resolvidos.** O `04_problemas.md` foi gerado com `@@P …@@` pelo `guia.py`. Cada solução tem juiz local + estresse ≥ 200 contra um oráculo em Python independente.
- **GUIA de 13 passos (~2.900 linhas).** O `reproduzir` dá 10 → 44 testes e a cópia reconstruída é idêntica à solução.

Segunda referência de software, **dentro** deste repositório: o **Compute Lab** (`algoritmos/cs_interdiciplinary/`, caps. 5–7 do Sedgewick & Wayne, Java, esqueleto do kit). Ele exemplifica melhor:
- **Tema largo em camadas** (autômatos → Turing → SAT → VM → portas), um pacote por camada, com experimentos em arquivo próprio por passo: o registro nunca muda e cada passo troca o placeholder inteiro.
- **Livro com muitos erros:** a §8 da teoria tem 31 linhas, cada uma com evidência (teste do lab ou o digest da fonte), e vários 💥 são o código impresso no livro.
- **Co-simulação em passo travado** (CPU de portas × VM, 1000 programas aleatórios) como o teste que acha o que os exemplos da fonte não acham.
- **Raiz vazia no `guia.py`** (`--raiz R=`) para inserir `testdata/` e `problemas/` no GUIA; GUIA de 15 passos, `reproduzir` 8 → 63 testes com lint, cópia idêntica à solução.

Terceira referência de software, para **duas linguagens lado a lado**: o **Algs Lab** (`algoritmos/princeton_algorithm_book/`, o *Algorithms* 4ª ed. inteiro, Java + Kotlin, esqueleto do kit). Ele exemplifica melhor:
- **Dois projetos com `testdata/` e `problemas/` comuns na raiz**, mesmo pacote e mesmos nomes de classe e de teste; o GUIA põe o Java no corpo e o Kotlin em `<details>`, e os contadores têm de sair iguais (o `Rng` do kit e a mesma ordem de consumo garantem isso).
- **Contadores no lugar de cronômetro em todos os testes de desempenho** (razões dobradas, compares fixos das figuras do livro, N²/2 nos piores casos), e os traces das figuras conferidos linha a linha.
- **Variantes certa × errada no mesmo experimento** (`HashMode.ABS`, `Variant.SETTLED`, `Order.REVERSE_POST_OF_G`, `Residual.FORWARD_ONLY`): o 💥 já aparece na saída da CLI, e o teste prova qual é a certa.
- **O lab como oráculo do juiz local** (`--raw` na CLI): `juiz.py estresse` com `lab juiz --raw -- gerar {seed}` e `lab juiz --raw -- -`.
- **Tamanho e divisão:** 22 passos e 108 testes por linguagem, `reproduzir` 21 → 216. São ~20.000 linhas (o livro inteiro, duas vezes), divididas em `GUIA.md` (índice, progresso, passo 0, checklist final; ~150 linhas) e seis partes em `guia/`, uma por capítulo, de 2.700 a 4.400 linhas cada. É o teto para "livro inteiro × duas linguagens", não a meta de um tema normal.

Quarta referência de software, para **sistemas** com processos, banco e rede: o **Agentic Factory Lab** (`IA/agentic-software-factory/`, conversa de 233 páginas com IA, Go, esqueleto do kit). Ele exemplifica melhor:
- **Fonte e lab no mesmo experimento:** cada saída da CLI traz a linha "fonte" (o comportamento do PDF, reproduzido) e a linha "lab".
- **Real por padrão, falso só na fronteira:** git, SQLite, processos e HTTP são de verdade nos testes; `gh` e o modelo são executáveis falsos em shell. A ARQUITETURA diz o que foi conferido contra o serviço real e o que não foi.
- **Nenhum arquivo evolui entre os passos 1 e 16**; o 17, acrescentado depois, edita os anteriores com diffs visíveis e `@@edit`. `reproduzir` 29 → 175 testes, cópia igual à solução.

Para forma e tom de UI, os labs Android acima continuam valendo.

**Escada de problemas (`04_problemas.md`)**: o formato está em [`modelos/04_problemas.md`](modelos/04_problemas.md) e segue a convenção do compêndio de competição do usuário (níveis 🟢 1 → 🔴 5, problemas de Codeforces/AtCoder/CSES/SPOJ/UVa/beecrowd/LeetCode com dicas, código pronto para o juiz). Se `AMBIENTE_LOCAL.md` apontar o caminho desse compêndio, leia os documentos dele sobre o tema e linke-os na seção "Para continuar".

## O que ler em cada um

> Estes labs usam o nome antigo da pasta, `03_projeto_pratico/`. Copie a forma, não o nome: labs novos seguem o [`PROMPT.md` §1.4](PROMPT.md#14-nome-do-lab).

1. `03_projeto_pratico/README.md`: como o lab se apresenta (o que o app faz, pronto × você escreve, perguntas cobertas).
2. `03_projeto_pratico/GUIA.md`: o **sumário**, o **passo 0** e **dois passos completos** (um com 💥 validado e um de testes). Observe o tamanho: cada passo tem o código inteiro dos arquivos, o porquê, a verificação, o experimento que quebra e a pergunta de entrevista.
3. `03_projeto_pratico/ARQUITETURA.md`: a seção "onde mora cada mecanismo" e a de escala.
4. `01_teoria.md` (seções e a tabela de correções da fonte) e as 3 primeiras perguntas de `02_perguntas_e_respostas.md`.

## Ordem de grandeza (para calibrar)

| Entregável | Referências têm |
|---|---|
| `01_teoria.md` | 8–9 seções numeradas, tabelas, armadilhas com 🔬, tabela "o que a fonte erra" com 6–10 linhas |
| `02_perguntas_e_respostas.md` | 20–30 perguntas, ~1/3 [Staff], code review, simulado final |
| `GUIA.md` | 12–15 passos (0…N + bônus), 2.500–4.000 linhas, 25–45 testes ao final |
| Esqueleto | compila, 3–6 testes de fumaça dos instrumentos, placeholders apontando o passo |
| `mobile+backend` | o mesmo, por lado: esqueleto do servidor sobe e responde `501` com o passo; `contrato/openapi.yaml` + fixtures desde o passo 0 |

Referência para **um livro, um lab por capítulo** e para **C**: os 23 labs do *Extreme C* (`algoritmos/c-programming/`, esqueleto `c`). Comece pelo `cap01_recursos_essenciais/`, o piloto que os outros seguiram. Eles exemplificam melhor:
- **Índice único** (`README.md` da pasta) com trilhas por objetivo de entrevista, contagem de testes e espaço em disco.
- **Versão ingênua e corrigida no mesmo build**, cada uma com teste, e o código que nem compila com `-Werror` em `exemplos/`.
- **Sistemas e kernel:** passos só do Linux rodam no contêiner e viram `SKIP` com motivo no macOS; o que não dá para executar (carregar um módulo) é roteiro marcado como tal.
- **Verificar em vez de sortear:** nos caps. 13 e 14, um explorador percorre todas as intercalações antes de usar threads reais.
