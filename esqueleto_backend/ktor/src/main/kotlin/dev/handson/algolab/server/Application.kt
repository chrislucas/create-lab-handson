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
  // O emulador alcança o 127.0.0.1 do computador pelo endereço 10.0.2.2: não precisa de 0.0.0.0.
  // HOST=0.0.0.0 expõe o servidor à rede local; use só para um aparelho físico no mesmo Wi-Fi.
  val host = System.getenv("HOST") ?: "127.0.0.1"
  val port = System.getenv("PORT")?.toIntOrNull() ?: 8080
  val clock = if (System.getenv("CLOCK") == "manual") ManualClock() else SystemClock
  val graph = AppGraph(clock, debug = System.getenv("DEBUG") == "1")
  embeddedServer(Netty, port = port, host = host) { module(graph) }.start(wait = true)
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
