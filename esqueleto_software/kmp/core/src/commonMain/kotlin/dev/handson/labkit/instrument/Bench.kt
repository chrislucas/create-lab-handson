package dev.handson.labkit.instrument

import kotlin.concurrent.Volatile
import kotlin.time.TimeSource

/** Resumo das execuções medidas. */
data class Stats(val name: String, val runs: Int, val minNanos: Long, val medianNanos: Long, val meanNanos: Long, val maxNanos: Long) {
  override fun toString() =
    "$name: mediana ${formatNanos(medianNanos)} (min ${formatNanos(minNanos)}, média ${formatNanos(meanNanos)}, " +
      "max ${formatNanos(maxNanos)}, $runs execuções)"
}

/** Guarda o último resultado para o compilador não eliminar a chamada medida. */
@Volatile
private var sink: Any? = null

/**
 * Mini-benchmark para comparar versões de um algoritmo. Na JVM e no Android, o aquecimento importa (JIT); no
 * Native e no Wasm, o código já é compilado antes. Os números comparam versões na MESMA plataforma e máquina; comparar
 * plataformas é um experimento à parte. Para números publicáveis, use kotlinx-benchmark (Ajustes: kotlinx-benchmark).
 */
fun <T> measure(name: String, warmup: Int = 5, runs: Int = 10, fn: () -> T): Stats {
  val w = if (warmup <= 0) 5 else warmup
  val r = if (runs <= 0) 10 else runs
  repeat(w) { sink = fn() }
  val d = LongArray(r) {
    val start = TimeSource.Monotonic.markNow()
    sink = fn()
    start.elapsedNow().inWholeNanoseconds
  }
  d.sort()
  return Stats(name, r, d.first(), d[r / 2], d.sum() / r, d.last())
}

/**
 * Duração legível com 3 casas e ponto decimal, em aritmética inteira: o mesmo texto em toda plataforma (String.format
 * só existe na JVM, e Double.toString muda entre JVM, Native e Wasm).
 */
fun formatNanos(nanos: Long): String = when {
  nanos >= 1_000_000 -> fixed3((nanos + 500) / 1_000) + "ms"
  nanos >= 1_000 -> fixed3(nanos) + "µs"
  else -> "${nanos}ns"
}

/** [thousandths] / 1000 com 3 casas: 1234 → "1.234". */
private fun fixed3(thousandths: Long) = "${thousandths / 1000}." + (thousandths % 1000).toString().padStart(3, '0')
