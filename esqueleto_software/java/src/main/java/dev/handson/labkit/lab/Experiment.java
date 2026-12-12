package dev.handson.labkit.lab;

/**
 * Uma entrada da CLI (o equivalente à tela de um lab Android).
 *
 * @param step passo do GUIA em que nasce; 0 = pronto no esqueleto
 */
public record Experiment(String name, int step, String description, Runner run) {
  @FunctionalInterface
  public interface Runner {
    void run(Env env) throws Exception;
  }
}
