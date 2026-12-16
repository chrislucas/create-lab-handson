package dev.handson.algolab.server.platform

import io.ktor.http.HttpHeaders
import io.ktor.http.HttpStatusCode
import io.ktor.serialization.kotlinx.json.json
import io.ktor.server.application.Application
import io.ktor.server.application.install
import io.ktor.server.plugins.BadRequestException
import io.ktor.server.plugins.callid.CallId
import io.ktor.server.plugins.callid.callIdMdc
import io.ktor.server.plugins.calllogging.CallLogging
import io.ktor.server.plugins.contentnegotiation.ContentNegotiation
import io.ktor.server.plugins.statuspages.StatusPages
import io.ktor.server.request.path
import java.util.UUID

fun Application.installHttp() {
  install(ContentNegotiation) { json(WireJson) }
  install(CallId) {
    retrieveFromHeader(HttpHeaders.XRequestId)
    generate { UUID.randomUUID().toString() }
    replyToHeader(HttpHeaders.XRequestId)
  }
  install(CallLogging) {
    callIdMdc("request_id")
    filter { !it.request.path().startsWith("/healthz") }
  }
  install(StatusPages) {
    exception<ProblemException> { call, e ->
      call.respondProblem(Problem(type = e.type, title = e.title, status = e.status.value, detail = e.message))
    }
    exception<BadRequestException> { call, e ->
      // JSON malformado ou campo obrigatório ausente: a causa raiz explica melhor que a mensagem do Ktor.
      val root = generateSequence<Throwable>(e) { it.cause }.last()
      call.respondProblem(
        Problem(
          type = "https://algolab.handson.dev/problems/validation",
          title = "Requisição inválida",
          status = HttpStatusCode.BadRequest.value,
          detail = root.message?.lineSequence()?.first(),
        ),
      )
    }
    exception<Throwable> { call, e ->
      call.application.environment.log.error("erro não tratado", e)
      call.respondProblem(Problem(title = "Erro interno", status = HttpStatusCode.InternalServerError.value))
    }
  }
}
