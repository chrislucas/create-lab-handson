package dev.handson.labkit.experiments

import dev.handson.labkit.instrument.Counters
import dev.handson.labkit.instrument.Rng
import dev.handson.labkit.instrument.Tracer
import dev.handson.labkit.instrument.measure
import dev.handson.labkit.lab.Env
import dev.handson.labkit.lab.Experiment
import dev.handson.labkit.lab.Registry
import dev.handson.labkit.lab.pending
import dev.handson.labkit.lab.println

/**
 * Registro da CLI. No esqueleto, cada experimento do lab é um placeholder que aponta o passo do GUIA em que nasce;
 * "instrumentos" mostra os instrumentos prontos.
 */
fun registry() = Registry(
  Experiment("instrumentos", 0, "demonstra contadores, trace, gerador e benchmark", ::instruments),
  // TODO(passo 1): troque pelos experimentos do lab, cada um com pending(<passo>) até o passo dele.
  Experiment("exemplo", 1, "placeholder do primeiro experimento") { pending(1) },
)

/** Ordena uma permutação pequena por inserção só para exercitar os instrumentos. */
internal fun instruments(env: Env) {
  val n = env.args.firstOrNull()?.toInt() ?: 8
  val a = IntArray(n) { it }
  env.rng.shuffle(a)
  env.out.println("entrada: ${a.contentToString()}")
  insertionSort(a, env.counters, env.tracer)
  env.out.println("saída:   ${a.contentToString()}")

  val input = IntArray(1000)
  val rng = Rng(env.seed)
  env.out.println(
    measure("insertion sort n=1000") {
      for (i in input.indices) input[i] = rng.nextInt(1_000_000)
      insertionSort(input, Counters.OFF, Tracer.OFF)
      input
    }.toString(),
  )
}

internal fun insertionSort(a: IntArray, c: Counters, tr: Tracer) {
  for (i in 1 until a.size) {
    for (j in i downTo 1) {
      c.inc("comparisons")
      if (a[j - 1] <= a[j]) break
      a[j - 1] = a[j].also { a[j] = a[j - 1] }
      c.inc("swaps")
      tr.event(1) { "troca ${j - 1}↔$j → ${a.contentToString()}" }
    }
  }
}
