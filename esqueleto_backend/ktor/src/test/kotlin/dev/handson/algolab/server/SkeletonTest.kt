package dev.handson.algolab.server

import dev.handson.algolab.server.platform.ManualClock
import dev.handson.algolab.server.platform.installHttp
import dev.handson.algolab.server.platform.respondNotImplemented
import io.ktor.client.statement.bodyAsText
import io.ktor.http.HttpStatusCode
import io.ktor.server.routing.get
import io.ktor.server.routing.routing
import io.ktor.server.testing.testApplication
import kotlinx.serialization.json.jsonObject
import kotlin.test.Test
import kotlin.test.assertEquals

/** Testes de fumaça do esqueleto: instrumentos e formato de erro. Continuam valendo até o fim do lab. */
class SkeletonTest {
  @Test
  fun `healthz responde com o relogio do servidor`() = withServer(ManualClock(startMs = 1_000)) {
    val response = client.getPath("/healthz")
    assertEquals(HttpStatusCode.OK, response.status)
    assertEquals(json("""{"status":"ok","now_ms":1000}"""), json(response.bodyAsText()))
  }

  @Test
  fun `placeholder responde 501 problem+json com o passo do GUIA`() = testApplication {
    application {
      installHttp()
      routing { get("/x") { call.respondNotImplemented(passo = 7) } }
    }
    val response = client.getPath("/x")
    assertEquals(HttpStatusCode.NotImplemented, response.status)
    assertEquals("application/problem+json", response.headers["Content-Type"]?.substringBefore(';'))
    assertEquals("7", json(response.bodyAsText()).jsonObject["passo"].toString())
  }

  @Test
  fun `relogio manual so anda quando mandam`() {
    val clock = ManualClock(startMs = 0)
    assertEquals(0, clock.nowMs())
    assertEquals(15_001, clock.advance(15_001))
  }
}
