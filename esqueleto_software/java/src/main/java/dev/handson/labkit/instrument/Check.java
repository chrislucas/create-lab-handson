package dev.handson.labkit.instrument;

import java.util.function.Consumer;
import java.util.function.Function;

/**
 * Teste de propriedade mínimo: gera {@code n} casos com {@code Rng(seed)} e confere {@code property} em cada um
 * (ela falha lançando AssertionError, como os asserts do JUnit). Na primeira falha, diz o índice, a semente e o caso.
 * Uso típico: comparar o algoritmo com um oráculo de força bruta em entradas pequenas.
 */
public final class Check {
  private Check() {}

  public static <T> void forAll(long seed, int n, Function<Rng, T> generator, Consumer<T> property) {
    var rng = new Rng(seed);
    for (int i = 0; i < n; i++) {
      T c = generator.apply(rng);
      try {
        property.accept(c);
      } catch (AssertionError e) {
        throw new AssertionError(
            "propriedade falhou no caso %d (seed=%s): %s%ncaso: %s"
                .formatted(i, Long.toUnsignedString(seed), e.getMessage(), c),
            e);
      }
    }
  }
}
