package dev.handson.labkit.experiments

import dev.handson.labkit.lab.Exit
import dev.handson.labkit.lab.runCli
import java.io.ByteArrayOutputStream
import java.io.PrintStream
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class ExperimentsTest {
  private fun run(vararg args: String): Pair<Int, String> {
    val bytes = ByteArrayOutputStream()
    val ps = PrintStream(bytes, true, Charsets.UTF_8)
    return runCli(args.toList(), ps, ps, registry()) to bytes.toString(Charsets.UTF_8)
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
}
