use std::fmt;
use std::hint::black_box;
use std::time::{Duration, Instant};

/// `warmup` execuções descartadas, depois `runs` medidas (0 = padrão: 3 e 10).
#[derive(Debug, Clone, Copy, Default)]
pub struct BenchOptions {
    pub warmup: usize,
    pub runs: usize,
}

/// Resumo das execuções medidas.
#[derive(Debug, Clone)]
pub struct Stats {
    pub name: String,
    pub runs: usize,
    pub min: Duration,
    pub median: Duration,
    pub mean: Duration,
    pub max: Duration,
}

impl fmt::Display for Stats {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "{}: mediana {} (min {}, média {}, max {}, {} execuções)",
            self.name,
            format_duration(self.median),
            format_duration(self.min),
            format_duration(self.mean),
            format_duration(self.max),
            self.runs
        )
    }
}

/// Mini-benchmark para comparar versões de um algoritmo na CLI. Rode em `--release`. Para números
/// publicáveis, use criterion ou divan (Ajustes). `black_box` impede o compilador de eliminar a chamada.
pub fn measure<T>(name: &str, opts: BenchOptions, mut f: impl FnMut() -> T) -> Stats {
    let warmup = if opts.warmup == 0 { 3 } else { opts.warmup };
    let runs = if opts.runs == 0 { 10 } else { opts.runs };
    for _ in 0..warmup {
        black_box(f());
    }
    let mut d: Vec<Duration> = (0..runs)
        .map(|_| {
            let start = Instant::now();
            black_box(f());
            start.elapsed()
        })
        .collect();
    d.sort();
    let total: Duration = d.iter().sum();
    Stats {
        name: name.to_string(),
        runs,
        min: d[0],
        median: d[runs / 2],
        mean: total / runs as u32,
        max: d[runs - 1],
    }
}

/// Duração legível, no mesmo formato das outras linguagens do kit.
pub fn format_duration(d: Duration) -> String {
    let nanos = d.as_nanos();
    if nanos >= 1_000_000 {
        format!("{:.3}ms", nanos as f64 / 1e6)
    } else if nanos >= 1_000 {
        format!("{:.3}µs", nanos as f64 / 1e3)
    } else {
        format!("{nanos}ns")
    }
}
