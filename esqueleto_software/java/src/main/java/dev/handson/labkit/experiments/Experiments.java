package dev.handson.labkit.experiments;

import dev.handson.labkit.instrument.Bench;
import dev.handson.labkit.instrument.Counters;
import dev.handson.labkit.instrument.Rng;
import dev.handson.labkit.instrument.Tracer;
import dev.handson.labkit.lab.Env;
import dev.handson.labkit.lab.Experiment;
import dev.handson.labkit.lab.PendingStepException;
import dev.handson.labkit.lab.Registry;
import java.util.Arrays;

/**
 * Registro da CLI. No esqueleto, cada experimento do lab é um placeholder que aponta o passo do GUIA em que nasce;
 * "instrumentos" mostra os instrumentos prontos.
 */
public final class Experiments {
  private Experiments() {}

  public static Registry registry() {
    return new Registry(
        new Experiment("instrumentos", 0, "demonstra contadores, trace, gerador e benchmark", Experiments::instruments),
        // TODO(passo 1): troque pelos experimentos do lab, cada um com PendingStepException.pending(<passo>) até o passo dele.
        new Experiment("exemplo", 1, "placeholder do primeiro experimento", env -> {
          throw PendingStepException.pending(1);
        }));
  }

  /** Ordena uma permutação pequena por inserção só para exercitar os instrumentos. */
  static void instruments(Env env) {
    int n = env.args().isEmpty() ? 8 : Integer.parseInt(env.args().getFirst());
    int[] a = new int[n];
    for (int i = 0; i < n; i++) a[i] = i;
    env.rng().shuffle(a);
    env.out().println("entrada: " + Arrays.toString(a));
    insertionSort(a, env.counters(), env.tracer());
    env.out().println("saída:   " + Arrays.toString(a));

    int[] input = new int[1000];
    var rng = new Rng(env.seed());
    env.out().println(Bench.measure("insertion sort n=1000", () -> {
      for (int i = 0; i < input.length; i++) input[i] = rng.nextInt(1_000_000);
      insertionSort(input, Counters.OFF, Tracer.OFF);
      return input;
    }));
  }

  static void insertionSort(int[] a, Counters c, Tracer tr) {
    for (int i = 1; i < a.length; i++) {
      for (int j = i; j > 0; j--) {
        c.inc("comparisons");
        if (a[j - 1] <= a[j]) break;
        int tmp = a[j - 1];
        a[j - 1] = a[j];
        a[j] = tmp;
        c.inc("swaps");
        if (tr.enabled()) { // no laço quente, teste antes: a lambda capturada custa uma alocação mesmo desligada
          final int k = j;
          tr.event(1, () -> "troca " + (k - 1) + "↔" + k + " → " + Arrays.toString(a));
        }
      }
    }
  }
}
