package dev.handson.labkit.experiments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.handson.labkit.lab.Cli;
import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;

class ExperimentsTest {
  @Test
  void readyExperimentsRunAndPlaceholdersPointToTheirStep() {
    var registry = Experiments.registry();
    for (var e : registry.all()) {
      var bytes = new ByteArrayOutputStream();
      var ps = new PrintStream(bytes, true, StandardCharsets.UTF_8);
      int code = Cli.run(new String[] {e.name(), "--trace"}, ps, ps, registry);
      assertEquals(e.step() > 0 ? Cli.EXIT_PENDING : Cli.EXIT_OK, code, bytes.toString(StandardCharsets.UTF_8));
    }
    var bytes = new ByteArrayOutputStream();
    var ps = new PrintStream(bytes, true, StandardCharsets.UTF_8);
    Cli.run(new String[] {"instrumentos", "--seed", "42"}, ps, ps, registry);
    String out = bytes.toString(StandardCharsets.UTF_8);
    assertTrue(out.contains("saída:   [0, 1, 2, 3, 4, 5, 6, 7]") && out.contains("comparisons"), out);
  }
}
