package dev.handson.labkit.lab;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;

class CliTest {
  private final Registry registry =
      new Registry(
          new Experiment("ok", 0, "conta", env -> {
            env.counters().add("draws", 3);
            env.tracer().event(0, () -> "draw " + env.rng().nextInt(100));
            env.out().println("args: " + env.args());
          }),
          new Experiment("todo", 4, "placeholder", env -> {
            throw PendingStepException.pending(4);
          }));

  private record Result(int code, String out) {}

  private Result run(String... args) {
    var bytes = new ByteArrayOutputStream();
    var ps = new PrintStream(bytes, true, StandardCharsets.UTF_8);
    int code = Cli.run(args, ps, ps, registry);
    return new Result(code, bytes.toString(StandardCharsets.UTF_8));
  }

  @Test
  void registryRejectsDuplicates() {
    Experiment.Runner noop = env -> {};
    assertThrows(IllegalArgumentException.class, () ->
        new Registry(new Experiment("a", 0, "", noop), new Experiment("a", 0, "", noop)));
  }

  @Test
  void cliListsRunsAndReportsPending() {
    assertCase(run(), Cli.EXIT_OK, "todo  passo 4");
    assertCase(run("ok", "--seed", "7", "--trace", "x"), Cli.EXIT_OK, "draw 87"); // SplitMix64(7) % 100 = 87
    assertCase(run("ok", "--", "--seed"), Cli.EXIT_OK, "args: [--seed]");
    assertCase(run("todo"), Cli.EXIT_PENDING, "nasce no passo 4");
    assertCase(run("nada"), Cli.EXIT_USAGE, "desconhecido");
    assertCase(run("ok", "--seed"), Cli.EXIT_USAGE, "precisa de um valor");
  }

  private static void assertCase(Result r, int code, String expected) {
    assertEquals(code, r.code(), r.out());
    assertTrue(r.out().contains(expected), () -> "saída:\n" + r.out() + "\nquer conter: " + expected);
  }
}
