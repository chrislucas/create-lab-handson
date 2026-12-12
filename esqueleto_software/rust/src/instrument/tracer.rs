/// Guarda eventos do algoritmo (um por linha, indentados pela profundidade da recursão) até um limite; o resto
/// é contado em `dropped`. Use para ver o algoritmo andar em entradas pequenas. `event` recebe uma closure:
/// desligado, a mensagem nem é montada.
#[derive(Debug)]
pub struct Tracer {
    enabled: bool,
    limit: usize,
    events: Vec<String>,
    dropped: usize,
}

impl Tracer {
    pub fn new(enabled: bool, limit: usize) -> Self {
        Tracer {
            enabled,
            limit: if limit == 0 { 1000 } else { limit },
            events: Vec::new(),
            dropped: 0,
        }
    }

    /// Desligado: `event` não faz nada.
    pub fn off() -> Self {
        Self::new(false, 0)
    }

    pub fn enabled(&self) -> bool {
        self.enabled
    }

    pub fn event(&mut self, depth: usize, message: impl FnOnce() -> String) {
        if !self.enabled {
            return;
        }
        if self.events.len() >= self.limit {
            self.dropped += 1;
            return;
        }
        self.events.push("  ".repeat(depth) + &message());
    }

    pub fn events(&self) -> &[String] {
        &self.events
    }

    pub fn dropped(&self) -> usize {
        self.dropped
    }
}
