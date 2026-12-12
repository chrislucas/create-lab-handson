package dev.handson.labkit.instrument;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class InstrumentTest {
  /** Vetores do SplitMix64: os mesmos nos testes dos esqueletos Go, Kotlin e Rust. */
  @Test
  void rngMatchesSplitMix64Vectors() {
    var r = new Rng(0);
    assertEquals(0xE220A8397B1DCDAFL, r.nextLong());
    assertEquals(0x6E789E6AA1B965F4L, r.nextLong());
    assertEquals(0x06C45D188009454FL, r.nextLong());

    var r7 = new Rng(7);
    var draws = new ArrayList<Integer>();
    for (int i = 0; i < 5; i++) draws.add(r7.nextInt(100));
    assertEquals(List.of(87, 4, 46, 3, 74), draws);

    var a = new ArrayList<>(List.of(0, 1, 2, 3, 4, 5, 6, 7, 8, 9));
    new Rng(42).shuffle(a);
    assertEquals(List.of(0, 9, 5, 8, 6, 4, 7, 2, 1, 3), a);
  }

  @Test
  void countersCountAndOffIsNoOp() {
    var c = new Counters();
    c.inc("b");
    c.add("a", 41);
    c.inc("a");
    assertEquals(42, c.get("a"));
    assertEquals(List.of("a", "b"), c.names());
    assertTrue(c.toString().contains("a 42"), c.toString());
    c.reset();
    assertEquals(0, c.get("a"));
    Counters.OFF.inc("x");
    assertEquals(0, Counters.OFF.get("x"));
  }

  @Test
  void tracerIndentsLimitsAndIsLazyWhenOff() {
    var t = new Tracer(true, 2);
    t.event(0, "raiz");
    t.event(2, () -> "folha " + 1);
    t.event(1, "descartado");
    assertEquals(List.of("raiz", "    folha 1"), t.events());
    assertEquals(1, t.dropped());
    Tracer.OFF.event(0, () -> {
      throw new AssertionError("montou a mensagem com o tracer desligado");
    });
  }

  @Test
  void benchOrdersStats() {
    int[] calls = {0};
    var s = Bench.measure("soma", 2, 5, () -> ++calls[0]);
    assertEquals(7, calls[0]);
    assertEquals(5, s.runs());
    assertTrue(s.minNanos() <= s.medianNanos() && s.medianNanos() <= s.maxNanos(), s.toString());
  }

  @Test
  void forAllReportsSeedAndCase() {
    Check.forAll(1, 200, r -> r.nextInt(10), n -> assertTrue(n >= 0 && n < 10));
    var e = assertThrows(AssertionError.class, () ->
        Check.forAll(3, 200, r -> r.nextInt(10), n -> {
          if (n == 9) throw new AssertionError("achei 9");
        }));
    assertTrue(e.getMessage().contains("seed=3") && e.getMessage().contains("caso: 9"), e.getMessage());
  }
}
