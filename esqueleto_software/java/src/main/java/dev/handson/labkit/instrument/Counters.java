package dev.handson.labkit.instrument;

import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Conta operações por nome (comparações, nós visitados, links atualizados…). Contar é determinístico; tempo não.
 * Compare algoritmos pelos contadores e confirme com o benchmark. Não é thread-safe: um por execução.
 */
public final class Counters {
  /** Desligado: todas as operações são no-op. */
  public static final Counters OFF = new Counters(false);

  private final boolean enabled;
  private final Map<String, long[]> values = new HashMap<>();

  public Counters() {
    this(true);
  }

  public Counters(boolean enabled) {
    this.enabled = enabled;
  }

  public boolean enabled() {
    return enabled;
  }

  public void inc(String name) {
    add(name, 1);
  }

  public void add(String name, long n) {
    if (enabled) values.computeIfAbsent(name, k -> new long[1])[0] += n;
  }

  public long get(String name) {
    long[] v = values.get(name);
    return v == null ? 0 : v[0];
  }

  public void reset() {
    values.clear();
  }

  /** Nomes em ordem alfabética. */
  public List<String> names() {
    return values.keySet().stream().sorted().toList();
  }

  /** Uma linha por contador, alinhada. */
  @Override
  public String toString() {
    int width = names().stream().mapToInt(String::length).max().orElse(0);
    var sb = new StringBuilder();
    for (String n : names()) sb.append(String.format(Locale.ROOT, "  %-" + width + "s %d%n", n, get(n)));
    return sb.toString();
  }
}
