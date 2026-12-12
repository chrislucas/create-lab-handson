package dev.handson.labkit.instrument;

import java.util.List;

/**
 * SplitMix64: pequeno, rápido e IGUAL nos esqueletos Go, Java, Kotlin e Rust do kit. Mesma semente, mesma sequência
 * em qualquer linguagem: dá para gerar um caso num lado e reproduzir no outro. Não é criptográfico. Os valores são
 * {@code long} tratados como sem sinal.
 */
public final class Rng {
  private long state;

  public Rng(long seed) {
    this.state = seed;
  }

  public long nextLong() {
    state += 0x9E3779B97F4A7C15L;
    long z = state;
    z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
    z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
    return z ^ (z >>> 31);
  }

  /** Inteiro em [0, n). Usa resto sem sinal (o mesmo das outras linguagens). */
  public int nextInt(int n) {
    if (n <= 0) throw new IllegalArgumentException("n deve ser > 0");
    return (int) Long.remainderUnsigned(nextLong(), n);
  }

  /** Número em [0, 1). */
  public double nextDouble() {
    return (nextLong() >>> 11) * 0x1.0p-53;
  }

  /** Fisher–Yates, de trás para a frente. */
  public <T> void shuffle(List<T> list) {
    for (int i = list.size() - 1; i > 0; i--) {
      int j = nextInt(i + 1);
      T tmp = list.get(i);
      list.set(i, list.get(j));
      list.set(j, tmp);
    }
  }

  public void shuffle(int[] a) {
    for (int i = a.length - 1; i > 0; i--) {
      int j = nextInt(i + 1);
      int tmp = a[i];
      a[i] = a[j];
      a[j] = tmp;
    }
  }
}
