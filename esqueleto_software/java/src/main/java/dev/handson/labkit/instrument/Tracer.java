package dev.handson.labkit.instrument;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/**
 * Guarda eventos do algoritmo (um por linha, indentados pela profundidade da recursão) até um limite; o resto é
 * contado em {@link #dropped()}. Use para ver o algoritmo andar em entradas pequenas.
 */
public final class Tracer {
  /** Desligado: {@code event} não faz nada (nem monta a mensagem). */
  public static final Tracer OFF = new Tracer(false, 0);

  private final boolean enabled;
  private final int limit;
  private final List<String> events = new ArrayList<>();
  private int dropped;

  public Tracer(boolean enabled, int limit) {
    this.enabled = enabled;
    this.limit = limit <= 0 ? 1000 : limit;
  }

  public boolean enabled() {
    return enabled;
  }

  /**
   * A mensagem só é montada se o tracer estiver ligado. Num laço quente, teste {@link #enabled()} antes: a lambda
   * que captura variáveis ainda é alocada a cada chamada.
   */
  public void event(int depth, Supplier<String> message) {
    if (!enabled) return;
    if (events.size() >= limit) {
      dropped++;
      return;
    }
    events.add("  ".repeat(depth) + message.get());
  }

  public void event(int depth, String message) {
    event(depth, () -> message);
  }

  public List<String> events() {
    return List.copyOf(events);
  }

  public int dropped() {
    return dropped;
  }
}
