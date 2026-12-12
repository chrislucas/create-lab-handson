use std::collections::HashMap;
use std::fmt;

/// Conta operações por nome (comparações, nós visitados, links atualizados…). Contar é determinístico;
/// tempo não. Compare algoritmos pelos contadores e confirme com o benchmark.
#[derive(Debug, Default)]
pub struct Counters {
    enabled: bool,
    values: HashMap<&'static str, u64>,
}

impl Counters {
    pub fn new(enabled: bool) -> Self {
        Counters {
            enabled,
            values: HashMap::new(),
        }
    }

    /// Desligado: todas as operações são no-op.
    pub fn off() -> Self {
        Self::new(false)
    }

    pub fn enabled(&self) -> bool {
        self.enabled
    }

    pub fn inc(&mut self, name: &'static str) {
        self.add(name, 1);
    }

    pub fn add(&mut self, name: &'static str, n: u64) {
        if self.enabled {
            *self.values.entry(name).or_default() += n;
        }
    }

    pub fn get(&self, name: &str) -> u64 {
        self.values.get(name).copied().unwrap_or(0)
    }

    pub fn reset(&mut self) {
        self.values.clear();
    }

    /// Nomes em ordem alfabética.
    pub fn names(&self) -> Vec<&'static str> {
        let mut names: Vec<_> = self.values.keys().copied().collect();
        names.sort_unstable();
        names
    }
}

/// Uma linha por contador, alinhada.
impl fmt::Display for Counters {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let names = self.names();
        let width = names.iter().map(|n| n.len()).max().unwrap_or(0);
        for n in names {
            writeln!(f, "  {n:<width$} {}", self.get(n))?;
        }
        Ok(())
    }
}
