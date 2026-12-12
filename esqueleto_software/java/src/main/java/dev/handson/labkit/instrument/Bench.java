package dev.handson.labkit.instrument;

import java.util.Arrays;
import java.util.Locale;
import java.util.function.Supplier;

/**
 * Mini-benchmark para comparar versões de um algoritmo na CLI. Na JVM, o aquecimento importa (JIT): os números só
 * valem depois dele, e comparam versões na mesma máquina. Para números publicáveis, use JMH.
 */
public final class Bench {
  /** Guarda o último resultado para o JIT não eliminar a chamada medida. */
  @SuppressWarnings("unused")
  private static volatile Object sink;

  private Bench() {}

  public record Stats(String name, int runs, long minNanos, long medianNanos, long meanNanos, long maxNanos) {
    @Override
    public String toString() {
      return "%s: mediana %s (min %s, média %s, max %s, %d execuções)"
          .formatted(name, format(medianNanos), format(minNanos), format(meanNanos), format(maxNanos), runs);
    }
  }

  /** Duração legível, sempre com ponto decimal (independe do locale da máquina). */
  public static String format(long nanos) {
    if (nanos >= 1_000_000) return String.format(Locale.ROOT, "%.3fms", nanos / 1e6);
    if (nanos >= 1_000) return String.format(Locale.ROOT, "%.3fµs", nanos / 1e3);
    return nanos + "ns";
  }

  public static <T> Stats measure(String name, int warmup, int runs, Supplier<T> fn) {
    if (warmup <= 0) warmup = 5;
    if (runs <= 0) runs = 10;
    for (int i = 0; i < warmup; i++) sink = fn.get();
    long[] d = new long[runs];
    long total = 0;
    for (int i = 0; i < runs; i++) {
      long start = System.nanoTime();
      sink = fn.get();
      d[i] = System.nanoTime() - start;
      total += d[i];
    }
    Arrays.sort(d);
    return new Stats(name, runs, d[0], d[runs / 2], total / runs, d[runs - 1]);
  }

  public static <T> Stats measure(String name, Supplier<T> fn) {
    return measure(name, 0, 0, fn);
  }
}
