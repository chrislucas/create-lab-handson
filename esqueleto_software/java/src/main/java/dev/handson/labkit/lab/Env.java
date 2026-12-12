package dev.handson.labkit.lab;

import dev.handson.labkit.instrument.Counters;
import dev.handson.labkit.instrument.Rng;
import dev.handson.labkit.instrument.Tracer;
import java.io.PrintStream;
import java.util.List;

/**
 * O que um experimento recebe: saída, argumentos e instrumentos já configurados pela CLI.
 * {@code counters} e {@code tracer} existem sempre; ficam desligados com --no-counters / sem --trace.
 */
public record Env(PrintStream out, List<String> args, long seed, Rng rng, Counters counters, Tracer tracer) {}
