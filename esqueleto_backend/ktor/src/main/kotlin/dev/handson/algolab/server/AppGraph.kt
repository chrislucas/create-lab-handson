package dev.handson.algolab.server

import dev.handson.algolab.server.platform.Clock
import dev.handson.algolab.server.platform.respondNotImplemented
import io.ktor.server.application.Application
import io.ktor.server.routing.Route
import io.ktor.server.routing.post

/**
 * DI manual: o grafo inteiro num lugar só (o AppContainer do servidor). Cada passo do GUIA acrescenta uma linha.
 * Fica separado do Application.kt (que não muda) para o guia.py versionar só este arquivo (@pN).
 */
class AppGraph(val clock: Clock, val debug: Boolean, val backgroundIntervalMs: Long = 1_000) {
  // TODO(passo N): os serviços do lab
}

/** As rotas do contrato (../contrato/openapi.yaml). No esqueleto, todas respondem 501 com o passo. */
fun Route.appRoutes(g: AppGraph) {
  post("/v1/exemplo") { call.respondNotImplemented(passo = 1) }
}

/**
 * Trabalho de fundo (faxina de TTL, reconciliação). Nos testes, backgroundIntervalMs = 0 desliga: eles avançam o
 * ManualClock e chamam a faxina à mão, sem depender do tempo real.
 */
fun Application.backgroundJobs(g: AppGraph) {
  if (g.backgroundIntervalMs <= 0) return
  // TODO(passo N): launch { while (isActive) { delay(g.backgroundIntervalMs); … } }
}
