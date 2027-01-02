# create-lab-handson

Prompts, modelos, esqueletos e scripts que ajudam a criar um laboratório de estudos sobre um determinado assunto: kit para gerar laboratórios hands-on de Android, backend e app + backend (sênior/staff).

Tudo o que uma LLM precisa para transformar um documento de tema (PDF, post, notas) em, no mesmo diretório:
`01_teoria.md` + `02_perguntas_e_respostas.md` + `<nome-do-lab>/` (projeto Android esqueleto que compila + `GUIA.md` passo a passo com checkboxes + README + ARQUITETURA).

## Glossário

As siglas usadas no kit (prompts, modelos, gotchas, esqueletos), em ordem alfabética. Cada lab novo acrescenta as que introduz ([`PROMPT.md`, Fase 6](PROMPT.md#4-fases-de-trabalho)).

| Sigla | Significado |
|---|---|
| 2FA | *Two-Factor Authentication*: autenticação em dois fatores |
| 2PC | *Two-Phase Commit*: protocolo que confirma uma transação em vários sistemas, com um coordenador |
| AAR | *Android Archive*: o pacote de uma biblioteca Android (código, recursos e regras de consumo do R8) |
| A/B | comparação de duas variantes com tudo o mais igual |
| ABI | *Application Binary Interface*: contrato binário entre código compilado (arquitetura de CPU no Android: `arm64-v8a`, `x86_64`) |
| AC | *Accepted*: veredito do juiz, resposta aceita |
| adb | *Android Debug Bridge*: CLI que fala com emulador e aparelho |
| AES-GCM | *Advanced Encryption Standard* em *Galois/Counter Mode*: cifra simétrica autenticada |
| AFK | *Away From Keyboard*: o programa roda sem ninguém olhando |
| AFN | Autômato Finito Não determinístico |
| AGP | *Android Gradle Plugin* |
| AGSL | *Android Graphics Shading Language*: a linguagem de shader do Skia no Android (API 33+); parecida com GLSL, mas não compatível |
| AICore | o serviço do sistema Android que guarda e executa o Gemini Nano no aparelho (modelo compartilhado entre apps, fora do APK) |
| AIDL | *Android Interface Definition Language*: a linguagem que descreve a interface de um serviço chamado de outro processo (Binder) |
| ANR | *Application Not Responding*: a main thread travada por tempo demais |
| AOF | *Append Only File*: persistência do Redis que grava cada escrita num log |
| AOSP | *Android Open Source Project* |
| AOT | *Ahead-Of-Time*: compilado (ou cacheado) antes da execução |
| API | *Application Programming Interface* |
| APK | *Android Package*: o pacote instalável do app |
| ART | *Android Runtime*: a máquina que executa o app (compila o dex com AOT ou JIT) |
| ASan, TSan, UBSan | *AddressSanitizer*, *ThreadSanitizer*, *UndefinedBehaviorSanitizer*: instrumentação do compilador que acusa erro de memória, *data race* e comportamento indefinido |
| ASCII | *American Standard Code for Information Interchange* |
| ASP.NET | *Active Server Pages .NET*: framework web da Microsoft |
| AST | *Abstract Syntax Tree*: árvore sintática abstrata |
| ATF | *Accessibility Test Framework*: a biblioteca do Google que analisa rótulo, alvo de toque e contraste de uma tela |
| ATS | *App Transport Security*: a regra do iOS que bloqueia HTTP sem TLS (exceções no `Info.plist`, como `NSAllowsLocalNetworking`) |
| AVD | *Android Virtual Device*: a configuração de um emulador |
| BFS, DFS | *Breadth-First Search*, *Depth-First Search*: busca em largura e em profundidade |
| BLE | *Bluetooth Low Energy*: o Bluetooth de baixo consumo |
| BOM | *Bill of Materials*: uma versão que fixa as de um conjunto de bibliotecas (ex.: Compose BOM) |
| BPF | *Berkeley Packet Filter*: a linguagem de filtros de pacotes do `tcpdump` |
| BTC, ETH | Bitcoin e Ether, as criptomoedas cujas cotações o lab Offline usa (`BTC-USD`, `ETH-USD`) |
| CA | *Certificate Authority*: autoridade certificadora (quem assina certificados TLS) |
| CAN | *Controller Area Network*: o barramento de comunicação entre os módulos de um veículo |
| CAS | *Compare-And-Swap*: troca atômica que só grava se o valor ainda é o que foi lido (base do `AtomicReference` e do `MutableStateFlow.update`) |
| CCB | Congregação Cristã no Brasil: a igreja cujo ensaio musical o lab Ensaio registra |
| CD | *Continuous Delivery* / *Deployment*: entrega ou implantação contínua (em CI/CD) |
| CDC | *Change Data Capture*: publicar as mudanças de um banco a partir do log de transações dele |
| CDCL | *Conflict-Driven Clause Learning*: técnica dos solvers SAT modernos |
| CDN | *Content Delivery Network*: rede de servidores que entrega conteúdo estático perto do usuário |
| CEH | `CoroutineExceptionHandler`: o último recurso de uma coroutine raiz para uma exceção não tratada (registrar, mandar ao relatório de quedas); num filho comum é ignorado |
| CEP | Código de Endereçamento Postal (Brasil) |
| CGNAT | *Carrier-Grade NAT*: a tradução de endereços feita pela operadora (bloco `100.64.0.0/10`) |
| CI | *Continuous Integration*: integração contínua |
| CIDR | *Classless Inter-Domain Routing*: endereçamento IP por prefixo (`/24`), sem classes |
| CIO | *Coroutine-based I/O*: engine de servidor do Ktor |
| CLI | *Command-Line Interface* |
| CORS | *Cross-Origin Resource Sharing*: os cabeçalhos com que um servidor deixa páginas de outra origem lerem as respostas dele |
| CMP | *Compose Multiplatform* |
| CmRDT | *Commutative Replicated Data Type*: CRDT por operações; exige entrega exatamente uma vez e causal |
| CP | *Constraint Programming*: programação por restrições |
| CPF | Cadastro de Pessoas Físicas: o documento fiscal brasileiro; dado pessoal que não pode sair na telemetria |
| CPU, GPU | *Central* / *Graphics Processing Unit* |
| CQRS | *Command Query Responsibility Segregation*: modelos separados para escrever e para ler |
| CRDT | *Conflict-free Replicated Data Type*: estrutura replicada que converge sem coordenação |
| CRLF | *Carriage Return + Line Feed*: fim de linha do Windows (`\r\n`) |
| CRUD | *Create, Read, Update, Delete*: guardar só o estado atual e alterá-lo no lugar |
| CSES | *Code Submission Evaluation System*: juiz online (CSES Problem Set) |
| CSV | *Comma-Separated Values*: texto em linhas com campos separados por vírgula |
| CV | coeficiente de variação: desvio padrão dividido pela média (o microbenchmark mostra em %) |
| CVE | *Common Vulnerabilities and Exposures*: o identificador público de uma falha de segurança conhecida |
| CvRDT | *Convergent Replicated Data Type*: CRDT por estado; o merge é associativo, comutativo e idempotente |
| DAO | *Data Access Object*: a interface de consultas do Room |
| DAU | *Daily Active Users*: usuários ativos por dia |
| dex | *Dalvik Executable*: o bytecode do Android dentro do APK |
| DHCP | *Dynamic Host Configuration Protocol*: o protocolo que entrega endereço IP e configuração de rede a um aparelho |
| DI | *Dependency Injection*: injeção de dependências |
| DLX | *Dancing Links*: estrutura do Algoritmo X de Knuth para cobertura exata |
| DNS | *Domain Name System* |
| DNSBL | *DNS-based Blocklist*: lista de bloqueio de endereços IP consultada por DNS |
| DNS-SD | *DNS-Based Service Discovery*: descoberta de serviços por registros DNS (PTR, SRV, TXT) |
| DP | *Dynamic Programming*: programação dinâmica, resolver um problema a partir de subproblemas guardados numa tabela |
| dpi | *dots per inch*: a densidade da tela (480 dpi = `xxhdpi`, 3 px por dp) |
| DPO | *Data Protection Officer*: o encarregado de dados pessoais (LGPD, GDPR) |
| dp, px | *density-independent pixel* e pixel físico |
| DSL | *Domain-Specific Language* |
| DSN | *Data Source Name*: a URL do Sentry que diz para onde mandar os eventos e com qual chave |
| DTIM | *Delivery Traffic Indication Message*: o intervalo em que o ponto de acesso Wi-Fi entrega broadcast e multicast a aparelhos em economia de energia |
| DTO | *Data Transfer Object* |
| e2e | *end-to-end*: ponta a ponta |
| ECN | *Explicit Congestion Notification*: aviso de congestionamento marcado nos cabeçalhos IP e TCP |
| ECR | *Elastic Container Registry*: o registry de imagens da AWS |
| ECS | *Elastic Container Service*: o serviço da AWS que roda contêineres sem um cluster Kubernetes |
| EDPB | *European Data Protection Board*: comitê europeu de proteção de dados |
| EGL | a interface entre o OpenGL ES e o sistema de janelas; o contexto EGL pertence à thread que o criou (exemplo de afinidade de thread) |
| EOF | *End Of File*; no heredoc, o marcador que fecha o texto |
| EPERM | *Operation not permitted*: código de erro do sistema (no Android 17, UDP sem a permissão de rede local) |
| ETag | *Entity Tag*: identificador de versão de uma resposta HTTP, usado em requisições condicionais |
| EXIF | *Exchangeable Image File Format*: metadados da foto; a tag `Orientation` (1, 3, 6, 8) diz como girar os pixels para ficar em pé |
| ext4, f2fs | sistemas de arquivos da partição `/data` do Android (o custo do `fsync` depende deles) |
| FAB | *Floating Action Button*: o botão flutuante do Material |
| FCM | *Firebase Cloud Messaging*: o serviço de mensagens push do Google, que acorda o app a partir do servidor |
| FIFO, LIFO | *First In, First Out* (fila) e *Last In, First Out* (pilha) |
| FIN, RST | os sinais do TCP que encerram uma conexão (*finish*, fim ordenado; *reset*, fim abrupto). Conexão que some sem nenhum dos dois fica "meio aberta" |
| FK | *Foreign Key*: chave estrangeira (coluna que aponta para a chave de outra tabela) |
| FMQ | *Fast Message Queue*: fila em memória compartilhada usada por HALs de áudio e sensores |
| FNV | *Fowler–Noll–Vo*: família de funções de hash (FNV-1a) |
| FTS | *Full-Text Search*: busca textual por índice invertido (no SQLite, FTS4 e FTS5) |
| FTS4, FTS5 | *Full-Text Search* versões 4 e 5: busca textual do SQLite (o Room gera tabelas FTS4 com `@Fts4` e FTS5 com `@Fts5`; o prefixo tem sintaxe diferente nas duas) |
| G1, C1 | continuidade geométrica (mesma direção da tangente na emenda de duas curvas) e paramétrica (mesma direção e velocidade) de ordem 1 |
| GA4 | Google Analytics 4 |
| GC | *Garbage Collector*: coletor de lixo |
| gcc, gdb | *GNU Compiler Collection* e *GNU Debugger* |
| GDPR | *General Data Protection Regulation*: a lei europeia de proteção de dados |
| GHCR | *GitHub Container Registry*: o registry de imagens do GitHub (`ghcr.io`) |
| GLSL | *OpenGL Shading Language*: a linguagem de shader do OpenGL |
| GMD | *Gradle Managed Device*: emulador criado e controlado pelo Gradle |
| GPS | *Global Positioning System*: localização por satélite; nos labs, o exemplo de recurso caro que um listener esquecido mantém ligado |
| gRPC | *gRPC Remote Procedure Calls*: RPC sobre HTTP/2 com Protocol Buffers |
| HAL | *Hardware Abstraction Layer*: o processo do fabricante que fala com o hardware, atrás de uma interface estável |
| HDU | *Hangzhou Dianzi University*: juiz online |
| HIDL | *HAL Interface Definition Language*: a linguagem das HALs do Android 8 a 10, substituída pelo AIDL |
| HLC | *Hybrid Logical Clock*: relógio híbrido, hora física + contador lógico |
| HPROF | *Heap Profile*: o formato de arquivo do heap dump completo da JVM e do ART, com os valores dos campos |
| HTML | *HyperText Markup Language* |
| HTTP | *Hypertext Transfer Protocol*: o protocolo de requisição e resposta da web |
| HTTP, HTTPS | *HyperText Transfer Protocol* (*Secure*: sobre TLS) |
| IA | Inteligência Artificial |
| IANA | *Internet Assigned Numbers Authority*: quem registra blocos de endereços, portas e números de protocolo |
| ICMP | *Internet Control Message Protocol*: as mensagens de controle e de erro do IP (o `ping` usa) |
| ICPC | *International Collegiate Programming Contest*: a Maratona de Programação mundial |
| ID | identificador |
| IDE | *Integrated Development Environment* |
| IDN | *Internationalized Domain Name*: nome de domínio com caracteres fora do ASCII, convertido para punycode (`xn--…`) |
| IGMP | *Internet Group Management Protocol*: como um host avisa a rede de que entrou num grupo multicast IPv4 |
| IHL | *Internet Header Length*: o tamanho do cabeçalho IPv4, em palavras de 32 bits |
| IME | *Input Method Editor*: o teclado virtual |
| I/O (IO), E/S | *Input/Output*: entrada e saída (`Dispatchers.IO`); nos textos em português, E/S |
| IP | *Internet Protocol* |
| IPC | *Inter-Process Communication*: comunicação entre processos (no Linux, também o nome do namespace que isola filas e memória compartilhada) |
| ISO 8601 | o padrão de data e hora em texto (`2026-12-22T12:00:34Z`) |
| JAR | *Java Archive* |
| JDBC | *Java Database Connectivity*: a API bloqueante de acesso a banco da JVM |
| JDK | *Java Development Kit* |
| JFR | *JDK Flight Recorder*: gravador de eventos da JVM |
| JIT | *Just-In-Time*: compilado durante a execução |
| JMH | *Java Microbenchmark Harness* |
| JNI | *Java Native Interface*: ponte entre a JVM e código nativo |
| JOL | *Java Object Layout*: mede o layout e o tamanho de objetos na JVM |
| JPEG, PNG | *Joint Photographic Experts Group*, *Portable Network Graphics*: formatos de imagem |
| JSON | *JavaScript Object Notation* |
| JSONL | *JSON Lines*: um JSON por linha (o `itens.jsonl` do receptor do Sentry Lab) |
| JVM | *Java Virtual Machine* |
| KB, MB, GB / KiB, MiB, GiB | kilo/mega/gigabyte (potências de 1000) / kibi/mebi/gibibyte (potências de 1024) |
| KDoc | o formato de comentário de documentação do Kotlin (`/** … */`), equivalente ao Javadoc |
| KMP | *Kotlin Multiplatform* |
| KMS | *Key Management Service*: serviço que guarda e usa chaves de criptografia |
| KNN | *k-Nearest Neighbors*: os k vizinhos mais próximos |
| KSP | *Kotlin Symbol Processing*: processamento de anotações em tempo de compilação |
| KYC | *Know Your Customer*: verificação de identidade do cliente (documento, selfie) |
| LAN | *Local Area Network*: rede local |
| LCS | *Longest Common Subsequence*: maior subsequência comum (no lab Coach, a nota do OCR: palavras da referência lidas em ordem) |
| LGPD | Lei Geral de Proteção de Dados (Lei 13.709/2018) |
| LLM | *Large Language Model*: modelo de linguagem (o assistente que gera os labs) |
| LLMNR | *Link-Local Multicast Name Resolution*: resolução de nomes por multicast na rede local |
| LMK | *Low Memory Killer*: o mecanismo do Android que mata processos quando falta memória |
| LRU | *Least Recently Used*: política de cache que descarta o menos usado recentemente |
| LSM-tree | *Log-Structured Merge-tree*: estrutura de armazenamento otimizada para escrita |
| LUT | *Lookup Table*: tabela com respostas prontas, no lugar de um cálculo repetido |
| LWW | *Last-Writer-Wins* (ou *Last-Write-Wins*): vence a escrita com o maior carimbo ou a maior versão |
| M3 | *Material 3* (Material Design 3) |
| MAC | *Media Access Control*: o endereço de 48 bits da interface de rede |
| MCP | *Model Context Protocol*: o protocolo que liga ferramentas externas a um agente |
| MD5, SHA | *Message-Digest Algorithm 5* e *Secure Hash Algorithm* (SHA-1, SHA-256): funções de hash criptográfico; MD5 e SHA-1 já têm colisões públicas |
| mDNS | *Multicast DNS*: resolução de nomes na rede local sem servidor DNS |
| ML Kit | *Machine Learning Kit*: biblioteca de ML do Google para apps |
| MRV | *Minimum Remaining Values*: heurística de backtracking (escolha a variável com menos opções) |
| ms | milissegundo |
| NBSP | *No-Break Space*: o espaço não separável (U+00A0), igual ao comum na tela e diferente nos bytes |
| PRNG | *Pseudorandom Number Generator*: gerador de números pseudoaleatórios |
| µs | microssegundo (um milésimo de milissegundo) |
| MTTD, MTTR | *Mean Time To Detect* e *Mean Time To Resolve*: tempo médio para detectar e para resolver um incidente |
| MTU | *Maximum Transmission Unit*: o maior pacote que um enlace carrega sem fragmentar |
| MVI | *Model-View-Intent* |
| MVP | *Minimum Viable Product*: produto mínimo viável (no kit, não é *Model-View-Presenter*) |
| MVVM | *Model-View-ViewModel* |
| NAN | *Neighbor Awareness Networking* (Wi-Fi Aware): descoberta e conexão direta entre aparelhos próximos |
| NAT | *Network Address Translation*: o roteador (ou a rede do emulador) troca o endereço de quem está atrás dele; multicast não atravessa |
| NAT64 | tradução entre IPv6 e IPv4 para redes só com IPv6 (prefixo `64:ff9b::/96`) |
| NDK | *Native Development Kit*: C/C++ (e Rust) no Android |
| NIO | *New I/O*: a API de I/O não bloqueante da JVM (`java.nio`) |
| NPE | *NullPointerException* |
| npm, pip | gerenciadores de pacotes do Node.js e do Python |
| NSC | *Network Security Config*: o XML do Android que diz quais destinos aceitam HTTP sem TLS e em quais certificados confiar |
| NSD | *Network Service Discovery*: a API do Android para mDNS/DNS-SD (`NsdManager`) |
| NTP | *Network Time Protocol*: sincroniza o relógio do aparelho com servidores de hora |
| OCI | *Open Container Initiative*: as especificações abertas do formato de imagem e da execução de contêineres |
| OCR | *Optical Character Recognition*: reconhecimento de texto numa imagem |
| OOM | *Out Of Memory*: falta de memória |
| OPA | *Open Policy Agent*: motor de políticas (regras como código) usado em CI e na admissão de clusters |
| OpenAPI | a especificação (3.1) que descreve uma API HTTP: rotas, corpos, respostas e erros, em YAML ou JSON |
| ORM | *Object-Relational Mapping*: biblioteca que mapeia tabelas para objetos (Exposed, Hibernate, Room) |
| OR-Set | *Observed-Remove Set*: conjunto CRDT em que a adição vence a remoção concorrente |
| OS | *Operating System*: sistema operacional |
| OT | *Operational Transformation*: edição colaborativa que transforma operações concorrentes (Google Docs); alternativa aos CRDTs |
| OTel | OpenTelemetry: padrão aberto de traces, métricas e logs |
| p50, p90, p95, p99 | percentis: 50%, 90%, 95% ou 99% das medidas ficam abaixo deste valor |
| P50, P90, P95, P99 | percentis 50, 90, 95 e 99: o valor abaixo do qual ficam 50, 90, 95 e 99 % das medidas (o P50 é a mediana) |
| PDF | *Portable Document Format* |
| PEP | *Python Enhancement Proposal* |
| PHP | *PHP: Hypertext Preprocessor*: a linguagem do app Laravel do livro de Docker |
| PID | *Process ID*: identificador do processo |
| PII | *Personally Identifiable Information*: dado que identifica uma pessoa (nome, e-mail, CPF) |
| PIN | *Personal Identification Number* |
| PK | *Primary Key*: chave primária |
| PN | *Positive-Negative Counter* (PN-Counter): contador CRDT com uma parcela de incrementos e outra de decrementos por réplica |
| PNG | *Portable Network Graphics*: formato das capturas de tela |
| POSIX | *Portable Operating System Interface*: o padrão de interface dos sistemas Unix (sinais, processos, arquivos) |
| PR | *Pull Request*: pedido de revisão e merge de um branch |
| PRAGMA | comando de configuração e inspeção do SQLite (`PRAGMA journal_mode`); não é sigla |
| PSS, RSS | *Proportional Set Size* e *Resident Set Size*: memória do processo (o PSS divide as páginas compartilhadas entre os processos que as usam) |
| pt-BR | português do Brasil (etiqueta de locale) |
| PTR | *Pointer*: o registro de DNS da consulta reversa (de endereço para nome) |
| QA | *Quality Assurance*: o time ou a etapa de testes de qualidade |
| QR | *Quick Response*: o código QR |
| QUIC | protocolo de transporte sobre UDP, base do HTTP/3 |
| R8 | não é sigla: o compilador do Android que reduz, otimiza e ofusca o código no build de release |
| RAM | *Random Access Memory* |
| RE | *Runtime Error*: veredito do juiz, o programa terminou com erro |
| RELRO | *RELocation Read-Only*: proteção do linker que torna tabelas de relocação somente leitura |
| REST | *Representational State Transfer* |
| RFC | *Request for Comments*: as especificações da IETF (ex.: RFC 9457, *Problem Details for HTTP APIs*) |
| RPC | *Remote Procedure Call*: chamada de função em outro processo ou máquina |
| RST | *Reset*: a flag do TCP que recusa ou derruba uma conexão |
| RTL | *Right-To-Left*: idiomas escritos da direita para a esquerda |
| RUM | *Real User Monitoring*: medição do desempenho na experiência real dos usuários |
| SAM | *Single Abstract Method*: interface com um único método abstrato, que o Kotlin deixa escrever como lambda |
| SAT | *Boolean Satisfiability*: satisfatibilidade booleana |
| SBOM | *Software Bill of Materials*: a lista de componentes (pacotes e versões) que há dentro de um artefato |
| SDK | *Software Development Kit* |
| SELinux | *Security-Enhanced Linux*: política do kernel que diz que processo acessa o quê |
| SEC | *Strong Eventual Consistency*: réplicas que receberam as mesmas atualizações estão no mesmo estado |
| SIGINT, SIGKILL, SIGSEGV, SIGTERM | sinais POSIX: interromper (o Ctrl+C), matar o processo (não pode ser tratado), acesso inválido à memória (o crash nativo) e pedir que termine (pode ser tratado) |
| SIGQUIT | sinal POSIX que o Android usa para pedir a pilha das threads num ANR |
| SLAAC | *Stateless Address Autoconfiguration*: o aparelho monta o próprio endereço IPv6 a partir do prefixo anunciado pelo roteador |
| SLI, SLO | *Service Level Indicator* (a medida, ex.: % de pagamentos concluídos) e *Service Level Objective* (a meta para ela) |
| SNMP | *Simple Network Management Protocol*: protocolo de gerência de equipamentos de rede |
| SO | sistema operacional |
| SPOJ | *Sphere Online Judge* |
| SQL | *Structured Query Language* |
| SRE | *Site Reliability Engineering*: a disciplina, e o time, de confiabilidade em produção |
| SR (latch) | *Set-Reset*: o latch básico de memória com duas portas NOR |
| SSD | *Solid-State Drive*: disco de memória flash |
| SSE | *Server-Sent Events*: fluxo de eventos do servidor para o cliente sobre HTTP |
| SSID | *Service Set Identifier*: o nome de uma rede Wi-Fi |
| SSM | *Source-Specific Multicast*: multicast em que o receptor escolhe também a origem (`232.0.0.0/8`) |
| SSRF | *Server-Side Request Forgery*: fazer o servidor buscar um endereço que o atacante não alcança (rede interna, metadados da nuvem) |
| SSS | *Symposium on Stabilization, Safety, and Security of Distributed Systems*: a conferência do artigo dos CRDTs (2011) |
| SYN | *synchronize*: o primeiro segmento de uma conexão TCP |
| TAOCP | *The Art of Computer Programming*, de Donald Knuth |
| TCC | *Transparency, Consent, and Control*: o controle de privacidade do macOS que nega acesso a pastas como `~/Documents` a quem não tem permissão |
| TCP | *Transmission Control Protocol* |
| TLB | *Translation Lookaside Buffer*: o cache de tradução de endereços da CPU, esvaziado numa troca de processo |
| TLE | *Time Limit Exceeded*: veredito do juiz, passou do tempo |
| TLS | *Transport Layer Security* |
| TOTP | *Time-based One-Time Password*: o código de 6 dígitos do autenticador |
| TTFB | *Time To First Byte*: tempo até o primeiro byte da resposta |
| TTID, TTFD | *Time To Initial Display* e *Time To Full Display*: tempo até o primeiro quadro e até a tela pronta (`reportFullyDrawn()`) |
| TTL | *Time To Live*: tempo de vida de um dado em cache |
| TUI | *Text-based User Interface*: interface no terminal |
| TUN | interface de rede virtual que entrega pacotes IP a um programa (a base do `VpnService`) |
| TXT | registro DNS de texto livre (chave=valor); no DNS-SD, os metadados do serviço anunciado |
| UAST | *Unified Abstract Syntax Tree*: a árvore de sintaxe que o Android Lint enxerga igual para Kotlin e Java |
| UDP | *User Datagram Protocol* |
| UE | União Europeia |
| UF | Unidade da Federação: o estado brasileiro (SP, MG…) |
| UI | *User Interface* |
| UID | *User ID*: o identificador numérico do usuário no Unix (no Android, um por app) |
| ULA | Unidade Lógica e Aritmética (em inglês, ALU) |
| URI | *Uniform Resource Identifier*: o identificador genérico do qual a URL é um caso |
| URL | *Uniform Resource Locator* |
| USB | *Universal Serial Bus* |
| UTC | *Coordinated Universal Time*: Tempo Universal Coordenado |
| UTF-8, UTF-16 | *Unicode Transformation Format*: codificações do Unicode em 8 e 16 bits |
| UTS | *UNIX Time-sharing System*: o namespace do Linux que isola o nome da máquina (hostname) |
| UUID | *Universally Unique Identifier*: identificador de 128 bits (o `event_id` do Sentry é um UUID sem hífens) |
| UVa | *Universidad de Valladolid*: o juiz online UVa |
| VINTF | *Vendor Interface*: a declaração do que o fabricante oferece e do que o framework exige, conferida no build e na atualização |
| VLM | *Vision-Language Model*: modelo de linguagem que também recebe imagem (ex.: `qwen2.5vl`) |
| VLSM | *Variable Length Subnet Mask*: dividir um bloco em sub-redes de tamanhos diferentes |
| VM | *Virtual Machine* (JVM, VM do colima); nas tabelas de Android, abreviação de *ViewModel* |
| VPN | *Virtual Private Network*: rede privada sobre a internet; no Android, mais uma `Network` ao lado do Wi-Fi e do celular |
| VTS | *Vendor Test Suite*: os testes que verificam se uma HAL cumpre o contrato |
| W3C | *World Wide Web Consortium*: o órgão de padrões da web (W3C Trace Context: `traceparent`, `baggage`) |
| WA | *Wrong Answer*: veredito do juiz, resposta errada |
| WAL | *Write-Ahead Log(ging)*: gravar a mudança num log antes de aplicá-la; modo de journal do SQLite e log de transações do Postgres |
| WAN | *Wide Area Network*: a rede de longa distância; num roteador doméstico, o lado da internet |
| Wasm | *WebAssembly* |
| WCAG | *Web Content Accessibility Guidelines*: as diretrizes de acessibilidade do W3C, com critérios numerados (ex.: 2.2.2 Pausar, parar, ocultar) |
| WSL | *Windows Subsystem for Linux*: o Linux que roda dentro do Windows (o Docker Desktop usa o WSL 2) |
| xcconfig | *Xcode configuration file*: arquivo de configurações de build do Xcode, por configuração (Debug, Release); `//` começa um comentário |
| XCUITest | o framework de testes de UI do Xcode, que dirige o app por acessibilidade |
| XML | *eXtensible Markup Language* |
| YAML | *YAML Ain't Markup Language* |

## Uso

Na raiz do repositório de estudos, cole no Claude Code:

```text
Siga create-lab-handson/PROMPT.md para <arquivo_fonte>.
```

`<arquivo_fonte>` é o documento do tema (PDF, post, `.md`). Tudo é criado no diretório dele: `01_teoria.md`, `02_perguntas_e_respostas.md` e o projeto em `<nome-do-lab>/`.

**Já tem um projeto Android?** Se houver um na pasta onde o Claude Code foi aberto (ou na do tema), o lab é construído dentro dele: o código vai para `<namespace>.labs.<algolab>`, os documentos para `labs/<algolab>/` e o esqueleto do kit não é usado ([`PROMPT.md` §1.2](PROMPT.md#12-projeto-android-existente)). Para forçar o esqueleto: `Ajustes: use o esqueleto`.

**Arquivos de código soltos** (ex.: um `.kt` ou `.go` ao lado do PDF, fora de um build) também são fonte: o assistente decide se cada um é ponto de partida (vira a versão ingênua e é melhorado), só referência ou descartado, e explica por quê ([`PROMPT.md` §1.3](PROMPT.md#13-arquivos-de-código-soltos)). Os originais nunca são alterados.

Opcional: uma segunda linha `Ajustes: …` (lista em [`PROMPT.md` §6](PROMPT.md#6-ajustes-que-você-pode-pedir)).

**Qualquer software: algoritmos, estruturas de dados, sistemas, ferramentas** (Go, Java, Kotlin ou Rust). Passe três caminhos: a descrição do que você quer estudar, as fontes (pasta com PDF/`.txt`/`.md`/código, ou um arquivo com links) e onde criar o lab:

```bash
create-lab-handson/scripts/novo_lab.py <descricao.md> <fontes> <destino> [--linguagem go|java|kotlin|rust|kmp|cmp] [--plano]
```

Labs de algoritmos servem para explorar ideias, entrevistas, aprender e competições: além de teoria, perguntas e GUIA, trazem a versão de competição e `04_problemas.md`, uma escada de problemas reais de juízes online (🟢 1 → 🔴 5) com o juiz local `juiz.py` (AC/WA/TLE/RE e teste de estresse contra o oráculo).

O script faz o inventário das fontes e abre o Claude Code no destino seguindo [`PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md), que encaminha para o prompt Android ou de backend quando o tema for desses tipos. Se o destino já for um projeto (ex.: um Gradle Kotlin/JVM recém-criado), o lab é construído dentro dele. Modelo da descrição: [`modelos/DESCRICAO.md`](modelos/DESCRICAO.md). Sem o script: [`PROMPT_SOFTWARE.md` → Como usar](PROMPT_SOFTWARE.md#como-usar).

**Backend ou app + backend** (o servidor também é assunto):

```text
Siga create-lab-handson/PROMPT_BACKEND.md para <arquivo_fonte>.
```

A LLM identifica a linguagem e o framework do backend pelas fontes (código, título, bibliotecas citadas; regra em [`backend/STACKS.md`](backend/STACKS.md)). No modo app + backend, o projeto tem `backend/`, `android/` e `contrato/`. Fonte fora deste repositório: use o caminho absoluto do kit.

O PROMPT não depende de um tema específico nem de caminhos absolutos. O que é deste repositório/máquina fica em dois arquivos: `REFERENCIAS.md` (labs prontos usados como padrão) e `AMBIENTE_LOCAL.md` (SDK, emuladores). Para usar em outro repositório, copie a pasta e reescreva esses dois.

## Conteúdo

| Arquivo | Para quê |
|---|---|
| [`PROMPT.md`](PROMPT.md) | as instruções: entradas, essência, entregáveis, fases (estudo → plano → solução validada → esqueleto → documentos → fechamento), qualidade, ajustes |
| [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md) | extensão para labs de backend e de app + backend: modo, identificação da stack, layout do projeto, contrato, 🔬 com `curl` e ponta a ponta |
| [`backend/ARQUITETURA_BACKEND.md`](backend/ARQUITETURA_BACKEND.md) | arquitetura padrão do servidor (camadas, contrato, erros RFC 9457, segurança, testes, escala, fronteira com o app) |
| [`backend/STACKS.md`](backend/STACKS.md) | como identificar linguagem e framework; roteiro por stack (Go, Ktor, Spring, Node, Python…) |
| [`ARQUITETURA.md`](ARQUITETURA.md) | arquitetura padrão de todos os projetos: stack, pastas, contrato MVVM+MVI, DI, use cases, escopos, Nav3, testes, como escalar |
| [`arch_android_atualizada.jpeg`](arch_android_atualizada.jpeg) | a imagem de referência da arquitetura (cópia da raiz) |
| [`REFERENCIAS.md`](REFERENCIAS.md) | os labs prontos que servem de padrão de forma, tom e profundidade, e a ordem de grandeza de cada entregável |
| [`GOTCHAS.md`](GOTCHAS.md) | armadilhas de build/teste/emulador já resolvidas; a LLM acrescenta as novas ao fim de cada lab |
| `AMBIENTE_LOCAL.md` | opcional, **fora do git** (`.gitignore`): SDK, AVDs e comandos da sua máquina. Crie o seu; o PROMPT o lê se existir |
| [`modelos/`](modelos/) | formato de `01_teoria`, `02_perguntas_e_respostas`, `04_problemas` (escada de juízes online), `GUIA`, `README` e `ARQUITETURA` do projeto (Android, backend e software) e da descrição passada ao `novo_lab.py` (`DESCRICAO.md`) |
| [`esqueleto/`](esqueleto/) | projeto Gradle base (pacote `dev.handson.labkit`) que compila e passa nos testes |
| [`PROMPT_SOFTWARE.md`](PROMPT_SOFTWARE.md) | labs de software de qualquer natureza (algoritmos, estruturas de dados, sistemas, linguagens, ferramentas): entradas descrição + fontes + destino, leitura de links, escolha da linguagem, projeto existente no destino, essência para algoritmos (oráculo, contadores, *trace*, reduções) |
| [`software/ARQUITETURA_SOFTWARE.md`](software/ARQUITETURA_SOFTWARE.md) | arquitetura padrão de um lab de software: núcleo puro, variantes, aplicações, experimentos, instrumentos, testes contra oráculo, medição |
| [`software/LINGUAGENS.md`](software/LINGUAGENS.md) | escolha da linguagem e, para Go, Java, Kotlin, Rust, KMP e CMP: estrutura, comandos, testes, *benchmark*, placeholder, parâmetros do `guia.py` |
| [`esqueleto_software/`](esqueleto_software/) | esqueletos `go/`, `java/`, `kotlin/`, `rust/` iguais entre si: CLI `lab` de experimentos, `Counters`, `Tracer`, `Rng` (SplitMix64, mesma sequência em todos), `Bench`, `forAll`, placeholder do passo; build, testes e lint verdes. `kmp/`: o mesmo lab em Kotlin Multiplatform (`:core` em `commonMain`, testado em JVM, Android, iOS e Wasm; `:cli` JVM). `cmp/`: o `kmp` mais uma tela Compose Multiplatform (`:shared`) e os apps Android, Desktop, Web (Wasm) e iOS (Xcode) |
| [`esqueleto_backend/go/`](esqueleto_backend/go/) | backend Go base: `net/http`, relógio injetável, erros RFC 9457, request ID, log `slog`, placeholder 501 com o passo; `go test -race` verde |
| [`scripts/README.md`](scripts/README.md) | **manual dos scripts**: argumentos, flags, variáveis de ambiente, códigos de saída e todas as combinações de uso |
| [`scripts/novo_projeto.sh`](scripts/novo_projeto.sh) | copia o esqueleto Android renomeando pacote, Application, tema e rótulo |
| [`scripts/novo_backend.sh`](scripts/novo_backend.sh) | copia um esqueleto de backend (`go`) renomeando o módulo |
| [`scripts/novo_lab.py`](scripts/novo_lab.py) | **ponto de entrada** de um lab a partir de descrição + fontes + destino: inventário (documentos, links, código, projeto no destino) e o Claude Code aberto com o pedido |
| [`scripts/novo_software.sh`](scripts/novo_software.sh) | copia um esqueleto de software (`go`, `java`, `kotlin`, `rust`) renomeando pacote/módulo/crate e põe o juiz local em `problemas/` |
| [`scripts/juiz.py`](scripts/juiz.py) | juiz local de problemas de juízes online (Kotlin, Java, Go, Rust): casos com limite de tempo, vereditos AC/WA/TLE/RE e estresse contra oráculo |
| [`scripts/limpar.py`](scripts/limpar.py) | **depois** de criar ou estudar um lab: analisa o que pode ser limpo (builds, scratchpads, caches, imagens Android, daemons do Gradle/Kotlin, VMs) e limpa só o que você escolher |
| [`scripts/guia.py`](scripts/guia.py) | gera o `GUIA.md` a partir da solução (`@@M arquivo@@`) e reproduz os passos sobre o esqueleto, compilando e testando cada um |
| [`historico/`](historico/) | versões anteriores do prompt e da arquitetura (a da raiz e a do Background Lab), só para consulta |

## Como o processo funciona

```
pasta do tema (PDFs)                      create-lab-handson/
        │                                  ├─ PROMPT.md  ─── instruções
        ▼                                  ├─ ARQUITETURA.md, GOTCHAS.md, modelos/
  1. Estudo ─────────▶ 01_teoria.md, 02_perguntas_e_respostas.md
  2. Plano ──────────▶ labs, instrumentos × assunto, DI, passos (mostrado no chat)
  3. Solução completa no scratchpad ◀── scripts/novo_projeto.sh + esqueleto/
        build + testes + 💥 validados por mutação + 🔬 no emulador
  4. Esqueleto ──────▶ <nome-do-lab>/ (só instrumentos + placeholders; compila)
                       ou o projeto Android existente + labs/<algolab>/ (§1.2)
  5. Documentos ─────▶ GUIA.md (scripts/guia.py: código da solução, passos reproduzidos), README.md, ARQUITETURA.md
  6. Fechamento ─────▶ README da raiz, GOTCHAS.md, glossário, relatório
```

## Depois do lab: liberar disco e memória

Criar ou estudar um lab deixa daemons do Gradle e do Kotlin vivos (2 a 4 GB cada), builds, caches e, às vezes, a solução no scratchpad do Claude Code. No macOS, a memória pesa no disco: a swap fica no mesmo volume e cresce até enchê-lo.

```bash
python3 create-lab-handson/scripts/limpar.py --listar                    # só ver
python3 create-lab-handson/scripts/limpar.py --apenas processos,builds   # ao terminar um lab
python3 create-lab-handson/scripts/limpar.py                             # disco acabando: tudo
```

Cada lab também termina com a seção **"Ao terminar: parar e liberar recursos"** no GUIA (resumida no README do projeto): os comandos para parar o que **aquele** lab liga e apagar o que ele ocupa. Com Docker, o padrão é:

```bash
make down                          # para os contêineres; volumes e imagens ficam
make limpar                        # + apaga volumes de teste, imagens construídas e cache de build
docker system df                   # quanto o Docker ainda ocupa
docker context use default         # o colima start troca o contexto de todos os projetos
colima stop -p <perfil>            # devolve CPU e memória; colima delete -p <perfil> apaga a VM inteira
```

O `limpar.py` cobre o que é compartilhado entre labs. O script mostra cada item com tamanho e risco (**seguro** = só recompila ou baixa de novo; **atenção** = leia a nota). Você escolhe os números e confirma. O que está em uso aparece à parte, com o motivo, e não é tocado. Manual: [`scripts/README.md`](scripts/README.md#limparpy).

## Porta ocupada: quem está usando?

Os labs sobem servidores locais (receptor, backend, servidor de WebSocket) em portas fixas, e dois labs podem querer a mesma, por exemplo a 8099. Quando o servidor não sobe por `Address already in use`, descubra quem está na porta antes de trocar de porta ou de parar alguma coisa.

```bash
lsof -nP -iTCP -sTCP:LISTEN                      # todas as portas TCP escutando: processo, PID, usuário, endereço
lsof -nP -iTCP:8099 -sTCP:LISTEN                 # só a 8099 (sem saída e código de saída 1 = livre)
lsof -nP -iUDP:5353                              # UDP não tem LISTEN: liste a porta direto
ps -o pid,ppid,user,lstart,command -p <PID>      # o comando inteiro, quando começou e o processo pai
lsof -a -p <PID> -d cwd                          # a pasta de onde ele roda: diz de qual projeto ou lab ele é
docker ps --filter publish=8099 --format '{{.Names}}\t{{.Ports}}'   # o container que publica a porta
```

Como ler o resultado:

- **`*:8099`** escuta em todas as interfaces, então outros aparelhos da rede alcançam a porta. **`127.0.0.1:8099`** só aceita conexões da própria máquina, e o emulador chega a ela por `10.0.2.2`. Um lab deve preferir o loopback e usar `0.0.0.0` só para aparelho físico na rede ([`backend/ARQUITETURA_BACKEND.md`](backend/ARQUITETURA_BACKEND.md), linha "Ambiente local").
- **O `COMMAND` vem cortado em 9 caracteres** (`com.docke`, `Kiro\x20H`). O nome inteiro está no `ps -p <PID>`.
- **Uma porta publicada por container** aparece no `lsof` como um processo do Docker, não como o servidor de dentro do container. Para saber qual container é, use o `docker ps --filter publish=`.
- **Portas que já vêm ocupadas:** no macOS, o Receptor AirPlay (`ControlCe`, Central de Controle) ocupa a 5000 e a 7000; ele se desliga em Ajustes → Geral → AirDrop e Handoff. O servidor do `adb` ocupa a 5037, e cada emulador usa um par de portas, como 5554 e 5555. Os daemons do Gradle e as IDEs abrem portas altas aleatórias em `127.0.0.1`.
- **Sem `sudo`, o `lsof` só mostra os seus processos.** Uma porta ocupada que não aparece na lista é de outro usuário ou do sistema: rode `sudo lsof -nP -iTCP:<porta> -sTCP:LISTEN`.
- **No Linux,** use `ss -ltnp` (TCP) e `ss -lunp` (UDP). Os processos de outros usuários só aparecem com `sudo`.

O que fazer depois:

- **O processo é seu** (o `cwd` é a pasta do lab que você está estudando): pare-o pelo caminho do lab. Use Ctrl+C no terminal dele, `docker compose down` ou os comandos da seção "Ao terminar" do GUIA. Se não houver outro jeito, use `kill <PID>`, que manda SIGTERM. Use `kill -9` só se o processo não sair, porque ele não deixa o servidor fechar arquivos e sockets.
- **O processo não é seu** (outro lab, outra sessão do assistente, banco de dados, sistema): não pare. Suba o seu servidor em outra porta, se o lab permitir (por exemplo, `receptor.py servir --porta 8100`, com o DSN e a URL do app apontando para ela). Uma porta livre qualquer: `python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'`.
- **Confira no fim:** `lsof -nP -iTCP:<porta> -sTCP:LISTEN` sem saída quer dizer que a porta foi liberada. É a mesma checagem do fim da seção "Ao terminar".

## Manutenção

- **Atualizar versões:** edite `esqueleto/gradle/libs.versions.toml` (e o `compileSdk`/`gradle-wrapper.properties` se preciso), rode `scripts/novo_projeto.sh <pasta_temporaria>/t testlab TestLab` e `./gradlew :app:assembleDebug :app:testDebugUnitTest` na cópia. Atualize a tabela de stack em `ARQUITETURA.md` §2.
- **Mudar a arquitetura padrão:** edite `ARQUITETURA.md` e, se afetar código, o `esqueleto/`. Os projetos antigos não mudam.
- **Validar o esqueleto (dez/2026):** build + 1 teste verdes com AGP 9.5.3, Gradle 9.9.3, Kotlin 2.5.0, Compose BOM 2026.12.00. Backend Go: `gofmt`, `go vet`, `go test -race` verdes com Go 1.25.6.
- **Esqueletos de software (dez/2026):** `go` (Go 1.25.6: `gofmt`, `go vet`, `go test -race`, 9 testes), `java` (JDK 25, Gradle 9.9.3, JUnit 6.1.3, `-Xlint:all -Werror`, 8 testes), `kotlin` (Kotlin 2.5.0, JDK 25, JUnit 6.1.3, `allWarningsAsErrors`, 8 testes), `rust` (Rust 1.99, edição 2024, `fmt` + `clippy -D warnings`, 8 testes), `kmp` (Kotlin 2.5.0, AGP 9.5.3, JDK 21; 10 testes em cada alvo: JVM, Android host, simulador iOS, Wasm/Node), `cmp` (o `kmp` + Compose Multiplatform 1.13.0; mais 2 testes de ViewModel em cada alvo, com a Web no Chrome, e 2 de UI no Desktop; o app iOS compilado com `xcodebuild` e aberto no simulador). Para validar depois de mexer: `scripts/novo_software.sh <tmp>/x <linguagem> xlab` e `make lint test` (Go, Rust), `./gradlew test` (Java, Kotlin) ou `make test-all` (KMP, CMP) na cópia; o experimento `instrumentos 1000 --seed 42` tem de contar `comparisons 252248` em todos. O `:core` do `kmp` e o do `cmp` são iguais: depois de mexer num, `diff -r esqueleto_software/kmp/core esqueleto_software/cmp/core` (sem `build/`).
- **Nova linguagem de software:** depois de um lab bom numa linguagem sem esqueleto, copie a base do lab (sem o assunto) para `esqueleto_software/<linguagem>/`, acrescente o caso em `scripts/novo_software.sh` e a seção em `software/LINGUAGENS.md`.
- **Nova stack de backend:** depois de um lab bom numa stack sem esqueleto, copie o esqueleto do lab (sem o assunto) para `esqueleto_backend/<stack>/`, acrescente o caso em `scripts/novo_backend.sh` e marque "validado" em `backend/STACKS.md`.
