//! Instrumentos de observação do laboratório: contadores, trace, gerador determinístico, mini-benchmark e
//! teste de propriedade. Vêm prontos; o assunto do lab os usa. Contadores e tracer desligados não fazem nada:
//! o algoritmo chama sem testar, e o benchmark passa `Counters::off()` / `Tracer::off()`.
mod bench;
mod check;
mod counters;
mod rng;
mod tracer;

pub use bench::{BenchOptions, Stats, format_duration, measure};
pub use check::for_all;
pub use counters::Counters;
pub use rng::Rng;
pub use tracer::Tracer;
