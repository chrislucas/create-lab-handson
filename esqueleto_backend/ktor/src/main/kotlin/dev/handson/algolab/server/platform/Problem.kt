package dev.handson.algolab.server.platform

import io.ktor.http.ContentType
import io.ktor.http.HttpStatusCode
import io.ktor.server.application.ApplicationCall
import io.ktor.server.response.respondText
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** RFC 9457 (application/problem+json): o único formato de erro do servidor. */
@Serializable
data class Problem(
  val type: String = "about:blank",
  val title: String,
  val status: Int,
  val detail: String? = null,
  /** Só nos placeholders do esqueleto: o passo do GUIA em que a rota nasce. */
  val passo: Int? = null,
)

/** Lance de qualquer camada; o StatusPages converte em problem+json. */
class ProblemException(val status: HttpStatusCode, val type: String, val title: String, detail: String? = null) :
  RuntimeException(detail ?: title)

val ProblemJson = ContentType("application", "problem+json")

val WireJson = Json {
  explicitNulls = false
  encodeDefaults = true
  ignoreUnknownKeys = true // o servidor tolera campos novos do app (evolução do contrato)
}

suspend fun ApplicationCall.respondProblem(problem: Problem) {
  respondText(WireJson.encodeToString(Problem.serializer(), problem), ProblemJson, HttpStatusCode.fromValue(problem.status))
}

/** O LabPlaceholder do backend: a rota existe e diz em que passo do GUIA nasce. */
suspend fun ApplicationCall.respondNotImplemented(passo: Int) {
  respondProblem(
    Problem(
      title = "Not Implemented",
      status = HttpStatusCode.NotImplemented.value,
      detail = "Implemente no GUIA.md (passo $passo) e troque este placeholder.",
      passo = passo,
    ),
  )
}

fun badRequest(detail: String): Nothing =
  throw ProblemException(HttpStatusCode.BadRequest, "https://algolab.handson.dev/problems/validation", "Requisição inválida", detail)
