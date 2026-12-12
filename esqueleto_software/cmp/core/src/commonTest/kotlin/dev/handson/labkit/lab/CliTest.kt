package dev.handson.labkit.lab

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertTrue

class CliTest {
  private val registry = Registry(
    Experiment("ok", 0, "conta") { env ->
      env.counters.add("draws", 3)
      env.tracer.event(0) { "draw ${env.rng.nextInt(100)}" }
      env.out.println("args: ${env.args}")
    },
    Experiment("todo", 4, "placeholder") { pending(4) },
  )

  private fun run(vararg args: String): Pair<Int, String> {
    val out = BufferOut()
    val code = runCli(args.toList(), out, out, registry)
    return code to out.toString()
  }

  @Test
  fun registryRejectsDuplicates() {
    assertFailsWith<IllegalArgumentException> { Registry(Experiment("a", 0, "") {}, Experiment("a", 0, "") {}) }
  }

  @Test
  fun cliListsRunsAndReportsPending() {
    assertCase(run(), Exit.OK, "todo  passo 4")
    assertCase(run("ok", "--seed", "7", "--trace", "x"), Exit.OK, "draw 87") // SplitMix64(7) % 100 = 87
    assertCase(run("ok", "--", "--seed"), Exit.OK, "args: [--seed]")
    assertCase(run("todo"), Exit.PENDING, "nasce no passo 4")
    assertCase(run("nada"), Exit.USAGE, "desconhecido")
    assertCase(run("ok", "--seed"), Exit.USAGE, "precisa de um valor")
  }

  private fun assertCase(result: Pair<Int, String>, code: Int, expected: String) {
    assertEquals(code, result.first, result.second)
    assertTrue(expected in result.second, "saída:\n${result.second}\nquer conter: $expected")
  }
}
