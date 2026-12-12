package dev.handson.labkit.lab;

import java.util.HashSet;
import java.util.List;
import java.util.Optional;

/** Os experimentos na ordem em que foram registrados; nomes únicos. */
public final class Registry {
  private final List<Experiment> list;

  public Registry(Experiment... experiments) {
    var seen = new HashSet<String>();
    for (var e : experiments) {
      if (e.name() == null || e.name().isBlank()) throw new IllegalArgumentException("experimento sem nome");
      if (!seen.add(e.name())) throw new IllegalArgumentException("experimento duplicado: " + e.name());
      if (e.run() == null) throw new IllegalArgumentException("experimento " + e.name() + " sem run");
    }
    this.list = List.of(experiments);
  }

  public List<Experiment> all() {
    return list;
  }

  public Optional<Experiment> find(String name) {
    return list.stream().filter(e -> e.name().equals(name)).findFirst();
  }
}
