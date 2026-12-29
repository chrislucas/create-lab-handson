package dev.handson.labkit.testing

import androidx.compose.runtime.Composer
import androidx.compose.runtime.CompositionTracer
import androidx.compose.runtime.InternalComposeTracingApi

/**
 * Diz QUAIS composables do app rodaram, e quantas vezes. O compilador do Compose já marca cada função
 * para o rastreamento do sistema; aqui a mesma marca vira um contador, sem mexer no código de produção.
 * Funções puladas não contam. Funções `inline` e as que devolvem valor contam junto de quem as chama.
 */
@OptIn(InternalComposeTracingApi::class)
object RecompositionTracer {
  private const val APP = "dev.handson.labkit."
  private val counts = sortedMapOf<String, Int>()

  fun install() = Composer.setTracer(
    object : CompositionTracer {
      override fun isTraceInProgress() = true

      override fun traceEventStart(key: Int, dirty1: Int, dirty2: Int, info: String) {
        if (!info.startsWith(APP)) return
        val name = info.substringBefore(" (").substringAfterLast('.').let { if (it == "<anonymous>") "λ " + info.substringAfter(" (").substringBefore(")") else it }
        counts.merge(name, 1, Int::plus)
      }

      override fun traceEventEnd() = Unit
    },
  )

  /** Roda [action] e devolve só o que recompôs por causa dela. */
  fun record(action: () -> Unit): Map<String, Int> {
    counts.clear()
    action()
    return counts.toMap()
  }
}
