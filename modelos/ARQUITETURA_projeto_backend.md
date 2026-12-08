<!--
MODELO de TEMA/03_projeto_pratico/ARQUITETURA.md para labs `backend` e `mobile+backend`.
Não repita os padrões gerais: linke para KIT/backend/ARQUITETURA_BACKEND.md (servidor) e KIT/ARQUITETURA.md (Android).
Escreva só o que é DESTE projeto. A seção 4 ("onde mora cada mecanismo") é a mais importante.
-->
# ARQUITETURA: <Algo Lab> (<Tema>)

> Padrões gerais: servidor em [`create-lab-handson/backend/ARQUITETURA_BACKEND.md`](<caminho relativo>/create-lab-handson/backend/ARQUITETURA_BACKEND.md); app Android em [`create-lab-handson/ARQUITETURA.md`](<caminho relativo>/create-lab-handson/ARQUITETURA.md) (imagem: [`arch_android_atualizada.jpeg`](<caminho relativo>/create-lab-handson/arch_android_atualizada.jpeg)).
> Aqui: o que foi escolhido **neste** projeto, por quê, e o que mudaria se o produto crescesse.

---

## 1. Modo e stack

| Item | Escolha | Evidência / motivo |
|---|---|---|
| Modo | `backend` / `mobile+backend` | <por quê> |
| Linguagem do backend | <ex.: Go 1.25> | <ex.: fontes em Go (`totp_server.go`), título do PDF> |
| Framework | <ex.: só `net/http`> | <ex.: as fontes usam a biblioteca padrão> |
| Bibliotecas | <lista curta> | <para quê> |
| Testes / lint | <ex.: `go test -race`, `gofmt`, `go vet`> | |
| Infraestrutura | <memória / Postgres via compose> | <o tema exige?> |
| App | <Kotlin + Compose, DI manual/Koin> | `KIT/ARQUITETURA.md` §6 |

## 2. Estrutura

```
03_projeto_pratico/
├── contrato/openapi.yaml        <fonte da verdade; exemplos = fixtures dos testes>
├── backend/
│   ├── cmd/server/              <…>
│   └── internal/
│       ├── platform/            <instrumentos: relógio, caos, log de requisições>
│       └── <feature>/           <o que demonstra>
└── android/
    └── app/src/main/kotlin/dev/handson/<algolab>/
        ├── core/                <…>
        └── feature/<feature>/   <…>
```

### Por que <decisão de estrutura não óbvia>?

## 3. Contrato

| Método e rota | Corpo | Respostas | Erros (`type`) | Idempotente? | Passo |
|---|---|---|---|---|---|
| `POST /v1/<…>` | `<…>` | `200 <…>` | `<…>` | sim/não (por quê) | <n> |

Versionamento e compatibilidade: <o que o servidor garante a apps antigos>.

## 4. Onde mora cada mecanismo do tema

| Mecanismo | Lado | Camada | Por quê |
|---|---|---|---|
| <ex.: geração do código TOTP> | app e servidor | domain (função pura) | testável com os vetores da RFC |
| <ex.: proteção contra replay> | servidor | app + store | precisa de estado compartilhado |
| <ex.: armazenamento da semente> | app | data/local (Keystore) | <…> |

Antipadrões evitados: <ligados à teoria §5>.

## 5. Dependências e ciclo de vida

- Backend: grafo montado à mão em `main` (<o que é singleton, o que é por requisição>).
- App: <DI manual/Koin>; <escopos relevantes>.

## 6. Testes deste projeto

| Lado | Nível | O quê | Ferramentas |
|---|---|---|---|
| backend | domínio | <…> | <…> |
| backend | borda (HTTP) | <…> contra os exemplos do contrato | <…> |
| backend | concorrência | <…> | `-race` / <…> |
| android | <…> | <…> | MockWebServer com as fixtures do contrato |
| e2e | roteiro 🔬 | app no emulador + servidor local | `curl`, `adb`, log do servidor |

O que fica fora dos testes automatizados, de propósito, e como se observa (🔬 no GUIA).

## 7. Desvios conscientes

- **<desvio>** (ex.: endpoint `/debug/clock`): por que aqui; como seria em produção.

## 8. Como este projeto escalaria

- **Fase 2:** <banco, migrações, várias instâncias: o que muda neste tema>.
- **Fase 3:** <módulos/serviços, contrato publicado, testes de contrato no CI>.
- **Fase 4:** <KMS/Vault, SLOs, deploy progressivo, compatibilidade com versões antigas do app>.
