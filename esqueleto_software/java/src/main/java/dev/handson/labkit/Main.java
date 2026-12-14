package dev.handson.labkit;

import dev.handson.labkit.experiments.Experiments;
import dev.handson.labkit.lab.Cli;

/** Comando lab: lista e roda os experimentos do laboratório. */
public final class Main {
  private Main() {}

  public static void main(String[] args) {
    System.exit(Cli.run(args, System.out, System.err, Experiments.registry()));
  }
}
