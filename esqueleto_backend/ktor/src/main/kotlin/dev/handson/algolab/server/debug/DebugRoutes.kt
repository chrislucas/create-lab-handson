package dev.handson.algolab.server.debug

import dev.handson.algolab.server.AppGraph
import dev.handson.algolab.server.platform.ManualClock
import dev.handson.algolab.server.platform.ProblemException
import io.ktor.http.HttpStatusCode
import io.ktor.server.request.receive
import io.ktor.server.response.respond
import io.ktor.server.routing.Route
import io.ktor.server.routing.post
import io.ktor.server.routing.route
import kotlinx.serialization.Serializable

@Serializable
data class ClockAdvance(val ms: Long)

/** Instrumentos (prontos): só existem com DEBUG=1. Acrescente aqui seed, contadores e caos do lab. */
fun Route.debugRoutes(g: AppGraph) {
  route("/debug") {
    post("/clock/advance") {
      val clock = g.clock as? ManualClock
        ?: throw ProblemException(HttpStatusCode.Conflict, "about:blank", "Relógio real", "suba o servidor com CLOCK=manual")
      clock.advance(call.receive<ClockAdvance>().ms)
      call.respond(mapOf("now_ms" to clock.nowMs()))
    }
  }
}
