package dev.handson.labkit.experiments

import dev.handson.labkit.lab.BufferOut
import dev.handson.labkit.lab.Exit
import dev.handson.labkit.lab.runCli
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class ExperimentsTest {
  private fun run(vararg args: String): Pair<Int, String> {
    val out = BufferOut()
    return runCli(args.toList(), out, out, registry()) to out.toString()
  }

  @Test
  fun readyExperimentsRunAndPlaceholdersPointToTheirStep() {
    for (e in registry().all) {
      val (code, out) = run(e.name, "--trace")
      assertEquals(if (e.step > 0) Exit.PENDING else Exit.OK, code, out)
    }
    val (_, out) = run("instrumentos", "--seed", "42")
    assertTrue("saída:   [0, 1, 2, 3, 4, 5, 6, 7]" in out && "comparisons" in out, out)
  }

  /** O mesmo número em todos os alvos e nas outras linguagens do kit (o gerador e o algoritmo são os mesmos). */
  @Test
  fun countersAreTheSameOnEveryPlatform() {
    val (code, out) = run("instrumentos", "1000", "--seed", "42")
    assertEquals(Exit.OK, code, out)
    assertTrue(Regex("""comparisons\s+252248""").containsMatchIn(out), out)
  }
}
