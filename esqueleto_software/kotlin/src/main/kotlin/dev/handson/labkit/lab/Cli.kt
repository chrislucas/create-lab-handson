package dev.handson.labkit.lab

import dev.handson.labkit.instrument.Counters
import dev.handson.labkit.instrument.Rng
import dev.handson.labkit.instrument.Tracer
import dev.handson.labkit.instrument.formatNanos
import java.io.PrintStream
import java.util.Locale

/** Mesmo comportamento e códigos de saída nas quatro linguagens do kit. */
object Exit {
  const val OK = 0
  const val FAILED = 1
  const val USAGE = 2
  const val PENDING = 3
}

const val TITLE = "Lab Kit"

private val USAGE =
  """
  uso:
    lab                                   lista os experimentos
    lab <experimento> [opções] [-- args]  roda um experimento

  opções:
    --seed N        semente do gerador (padrão 42): mesma semente, mesma execução
    --trace         imprime o trace do experimento
    --trace-limit N máximo de eventos guardados (padrão 1000)
    --no-counters   desliga os contadores (para medir tempo sem o custo deles)
  """.trimIndent() + "\n"

/** A CLI inteira; `main` só a chama. */
fun runCli(args: List<String>, out: PrintStream, err: PrintStream, registry: Registry): Int {
  if (args.isEmpty() || args[0] == "list") {
    list(out, registry)
    return Exit.OK
  }
  if (args[0] == "-h" || args[0] == "--help") {
    out.print(USAGE)
    return Exit.OK
  }
  val exp = registry.find(args[0]) ?: run {
    err.println("experimento desconhecido: \"${args[0]}\"\n")
    list(err, registry)
    return Exit.USAGE
  }
  var seed = 42L
  var traceLimit = 1000
  var trace = false
  var counting = true
  val rest = mutableListOf<String>()
  val a = args.drop(1)
  var i = 0
  while (i < a.size) {
    when (val arg = a[i]) {
      "--seed", "--trace-limit" -> {
        val value = a.getOrNull(i + 1) ?: run {
          err.println("$arg precisa de um valor")
          return Exit.USAGE
        }
        val n = value.toULongOrNull()?.toLong() ?: run {
          err.println("$arg: número inválido \"$value\"")
          return Exit.USAGE
        }
        if (arg == "--seed") seed = n else traceLimit = n.toInt()
        i++
      }
      "--trace" -> trace = true
      "--no-counters" -> counting = false
      "--" -> {
        rest += a.drop(i + 1)
        i = a.size
      }
      else -> rest += arg
    }
    i++
  }
  val env = Env(out, rest.toList(), seed, Rng(seed), Counters(counting), Tracer(trace, traceLimit))

  out.println("▶ ${exp.name} (seed=${seed.toULong()})")
  val start = System.nanoTime()
  val failure =
    try {
      exp.run(env)
      null
    } catch (p: PendingStepException) {
      out.println("⏳ ${exp.name}: ${p.message}")
      return Exit.PENDING
    } catch (e: Exception) {
      e
    }
  val elapsed = System.nanoTime() - start
  if (env.counters.names().isNotEmpty()) out.print("── contadores\n${env.counters}")
  if (env.tracer.enabled) {
    out.println("── trace (${env.tracer.events().size} eventos, ${env.tracer.dropped} descartados)")
    env.tracer.events().forEach { out.println("  $it") }
  }
  if (failure != null) {
    err.println("✘ ${exp.name}: $failure")
    return Exit.FAILED
  }
  out.println("✔ ${formatNanos(elapsed)}")
  return Exit.OK
}

private fun list(out: PrintStream, registry: Registry) {
  out.println("$TITLE: experimentos\n")
  val width = registry.all.maxOfOrNull { it.name.length } ?: 0
  val status = registry.all.associateWith { if (it.step > 0) "passo ${it.step}" else "pronto" }
  // Largura calculada: "passo 10" tem 8 caracteres e desalinharia uma coluna fixa de 7.
  val statusWidth = status.values.maxOfOrNull { it.length } ?: 0
  for (e in registry.all) {
    out.println(String.format(Locale.ROOT, "  %-${width}s  %-${statusWidth}s  %s", e.name, status.getValue(e), e.description))
  }
  out.print("\n" + USAGE)
}
