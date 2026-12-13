package dev.handson.labkit.lab;

import dev.handson.labkit.instrument.Bench;
import dev.handson.labkit.instrument.Counters;
import dev.handson.labkit.instrument.Rng;
import dev.handson.labkit.instrument.Tracer;
import java.io.PrintStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** A CLI inteira; {@code Main} só a chama. Mesmo comportamento e códigos de saída nas quatro linguagens do kit. */
public final class Cli {
  public static final String TITLE = "Lab Kit";
  public static final int EXIT_OK = 0;
  public static final int EXIT_FAILED = 1;
  public static final int EXIT_USAGE = 2;
  public static final int EXIT_PENDING = 3;

  static final String USAGE =
      """
      uso:
        lab                                   lista os experimentos
        lab <experimento> [opções] [-- args]  roda um experimento

      opções:
        --seed N        semente do gerador (padrão 42): mesma semente, mesma execução
        --trace         imprime o trace do experimento
        --trace-limit N máximo de eventos guardados (padrão 1000)
        --no-counters   desliga os contadores (para medir tempo sem o custo deles)
      """;

  private Cli() {}

  public static int run(String[] args, PrintStream out, PrintStream err, Registry registry) {
    if (args.length == 0 || args[0].equals("list")) {
      list(out, registry);
      return EXIT_OK;
    }
    if (args[0].equals("-h") || args[0].equals("--help")) {
      out.print(USAGE);
      return EXIT_OK;
    }
    var found = registry.find(args[0]);
    if (found.isEmpty()) {
      err.println("experimento desconhecido: \"" + args[0] + "\"\n");
      list(err, registry);
      return EXIT_USAGE;
    }
    var exp = found.get();
    long seed = 42;
    int traceLimit = 1000;
    boolean trace = false;
    boolean counting = true;
    List<String> rest = new ArrayList<>();
    var a = Arrays.asList(args).subList(1, args.length);
    for (int i = 0; i < a.size(); i++) {
      String arg = a.get(i);
      switch (arg) {
        case "--seed", "--trace-limit" -> {
          if (i + 1 >= a.size()) {
            err.println(arg + " precisa de um valor");
            return EXIT_USAGE;
          }
          long n;
          try {
            n = Long.parseUnsignedLong(a.get(i + 1));
          } catch (NumberFormatException e) {
            err.println(arg + ": número inválido \"" + a.get(i + 1) + "\"");
            return EXIT_USAGE;
          }
          if (arg.equals("--seed")) seed = n;
          else traceLimit = (int) n;
          i++;
        }
        case "--trace" -> trace = true;
        case "--no-counters" -> counting = false;
        case "--" -> {
          rest.addAll(a.subList(i + 1, a.size()));
          i = a.size();
        }
        default -> rest.add(arg);
      }
    }
    var env =
        new Env(out, List.copyOf(rest), seed, new Rng(seed), new Counters(counting), new Tracer(trace, traceLimit));

    out.println("▶ " + exp.name() + " (seed=" + Long.toUnsignedString(seed) + ")");
    long start = System.nanoTime();
    Exception failure = null;
    try {
      exp.run().run(env);
    } catch (PendingStepException p) {
      out.println("⏳ " + exp.name() + ": " + p.getMessage());
      return EXIT_PENDING;
    } catch (Exception e) {
      failure = e;
    }
    long elapsed = System.nanoTime() - start;
    if (!env.counters().names().isEmpty()) out.print("── contadores\n" + env.counters());
    if (env.tracer().enabled()) {
      out.println("── trace (" + env.tracer().events().size() + " eventos, " + env.tracer().dropped() + " descartados)");
      env.tracer().events().forEach(e -> out.println("  " + e));
    }
    if (failure != null) {
      err.println("✘ " + exp.name() + ": " + failure);
      return EXIT_FAILED;
    }
    out.println("✔ " + Bench.format(elapsed));
    return EXIT_OK;
  }

  private static void list(PrintStream out, Registry registry) {
    out.println(TITLE + ": experimentos\n");
    int width = registry.all().stream().mapToInt(e -> e.name().length()).max().orElse(0);
    // Largura calculada: "passo 10" tem 8 caracteres e desalinharia uma coluna fixa de 7.
    int statusWidth = registry.all().stream().mapToInt(e -> status(e).length()).max().orElse(0);
    for (var e : registry.all()) {
      out.printf("  %-" + width + "s  %-" + statusWidth + "s  %s%n", e.name(), status(e), e.description());
    }
    out.print("\n" + USAGE);
  }

  private static String status(Experiment e) {
    return e.step() > 0 ? "passo " + e.step() : "pronto";
  }
}
