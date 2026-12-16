package dev.handson.algolab.server

import dev.handson.algolab.server.debug.debugRoutes
import dev.handson.algolab.server.platform.ManualClock
import dev.handson.algolab.server.platform.SystemClock
import dev.handson.algolab.server.platform.installHttp
import io.ktor.server.application.Application
import io.ktor.server.engine.embeddedServer
import io.ktor.server.netty.Netty
import io.ktor.server.response.respond
import io.ktor.server.routing.get
import io.ktor.server.routing.routing
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class Health(val status: String, @SerialName("now_ms") val nowMs: Long)

fun main() {
  val port = System.getenv("PORT")?.toIntOrNull() ?: 8080
  val clock = if (System.getenv("CLOCK") == "manual") ManualClock() else SystemClock
  val graph = AppGraph(clock, debug = System.getenv("DEBUG") == "1")
  // 0.0.0.0: o emulador Android chega por 10.0.2.2 → interface do host.
  embeddedServer(Netty, port = port, host = "0.0.0.0") { module(graph) }.start(wait = true)
}

/** O servidor inteiro. Os testes sobem este mesmo módulo em memória (testApplication). */
fun Application.module(g: AppGraph) {
  installHttp()
  backgroundJobs(g)
  routing {
    get("/healthz") { call.respond(Health("ok", g.clock.nowMs())) }
    appRoutes(g)
    if (g.debug) debugRoutes(g)
  }
}
