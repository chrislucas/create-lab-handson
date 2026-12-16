package dev.handson.algolab.server

import dev.handson.algolab.server.platform.ManualClock
import io.ktor.client.HttpClient
import io.ktor.client.request.get
import io.ktor.client.request.post
import io.ktor.client.request.put
import io.ktor.client.request.setBody
import io.ktor.client.statement.HttpResponse
import io.ktor.http.ContentType
import io.ktor.http.contentType
import io.ktor.server.testing.ApplicationTestBuilder
import io.ktor.server.testing.testApplication
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.jsonObject
import java.io.File

/** Fixtures de ../contrato/fixtures: o mesmo arquivo que os testes do app leem. */
object Contract {
  private val dir = File(System.getProperty("contrato.dir") ?: error("contrato.dir não definido (ver build.gradle.kts)"))

  fun fixture(name: String): JsonObject = Json.parseToJsonElement(File(dir, "fixtures/$name").readText()).jsonObject
}

/** Sobe o módulo inteiro em memória (sem rede) com relógio manual e sem trabalho de fundo. */
fun withServer(
  clock: ManualClock = ManualClock(),
  block: suspend ApplicationTestBuilder.(graph: AppGraph) -> Unit,
) = testApplication {
  val graph = AppGraph(clock, debug = true, backgroundIntervalMs = 0)
  application { module(graph) }
  block(graph)
}

suspend fun HttpClient.putJson(path: String, body: String): HttpResponse = put(path) {
  contentType(ContentType.Application.Json)
  setBody(body)
}

suspend fun HttpClient.postJson(path: String, body: String): HttpResponse = post(path) {
  contentType(ContentType.Application.Json)
  setBody(body)
}

suspend fun HttpClient.getPath(path: String): HttpResponse = get(path)

fun json(text: String): JsonElement = Json.parseToJsonElement(text)
