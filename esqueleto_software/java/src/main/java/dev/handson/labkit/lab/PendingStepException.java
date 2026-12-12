package dev.handson.labkit.lab;

/** Placeholder do laboratório: o experimento (ou função) existe, mas o código dele nasce no passo {@code step}. */
public final class PendingStepException extends RuntimeException {
  private static final long serialVersionUID = 1L;
  private final int step;

  public PendingStepException(int step) {
    super("pendente: nasce no passo " + step + " do GUIA.md");
    this.step = step;
  }

  public int step() {
    return step;
  }

  /** Uso: {@code throw PendingStepException.pending(3);} */
  public static PendingStepException pending(int step) {
    return new PendingStepException(step);
  }
}
