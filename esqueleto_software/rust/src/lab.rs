//! Contrato dos experimentos, registro, placeholder que aponta o passo do GUIA e a CLI.
use crate::instrument::{Counters, Rng, Tracer, format_duration};
use std::fmt;
use std::io::Write;
use std::time::Instant;

pub const TITLE: &str = "Lab Kit";

/// Códigos de saída da CLI (iguais nos esqueletos de todas as linguagens).
pub mod exit {
    pub const OK: u8 = 0;
    pub const FAILED: u8 = 1;
    pub const USAGE: u8 = 2;
    pub const PENDING: u8 = 3;
}

/// Erro de um experimento. `Pending` é o placeholder: o código nasce no passo indicado.
#[derive(Debug)]
pub enum LabError {
    Pending(u32),
    Failed(String),
}

impl fmt::Display for LabError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            LabError::Pending(step) => write!(f, "pendente: nasce no passo {step} do GUIA.md"),
            LabError::Failed(msg) => f.write_str(msg),
        }
    }
}

impl std::error::Error for LabError {}

impl From<std::io::Error> for LabError {
    fn from(e: std::io::Error) -> Self {
        LabError::Failed(e.to_string())
    }
}

/// Uso: `return pending(3);` (ou `pending(3)?` dentro de uma função que devolve `Result`).
pub fn pending<T>(step: u32) -> Result<T, LabError> {
    Err(LabError::Pending(step))
}

/// O que um experimento recebe: saída, argumentos e instrumentos já configurados pela CLI.
pub struct Env<'a> {
    pub out: &'a mut dyn Write,
    pub args: Vec<String>,
    pub seed: u64,
    pub rng: Rng,
    pub counters: Counters,
    pub tracer: Tracer,
}

/// Uma entrada da CLI (o equivalente à tela de um lab Android). `step`: passo do GUIA em que nasce; 0 = pronto.
pub struct Experiment {
    pub name: &'static str,
    pub step: u32,
    pub description: &'static str,
    pub run: fn(&mut Env) -> Result<(), LabError>,
}

/// Os experimentos na ordem em que foram registrados; nomes únicos.
pub struct Registry {
    list: Vec<Experiment>,
}

impl Registry {
    pub fn new(list: Vec<Experiment>) -> Result<Self, String> {
        for (i, e) in list.iter().enumerate() {
            if e.name.is_empty() {
                return Err("experimento sem nome".into());
            }
            if list[..i].iter().any(|o| o.name == e.name) {
                return Err(format!("experimento duplicado: {:?}", e.name));
            }
        }
        Ok(Registry { list })
    }

    pub fn all(&self) -> &[Experiment] {
        &self.list
    }

    pub fn find(&self, name: &str) -> Option<&Experiment> {
        self.list.iter().find(|e| e.name == name)
    }
}

const USAGE: &str = "uso:
  lab                                   lista os experimentos
  lab <experimento> [opções] [-- args]  roda um experimento

opções:
  --seed N        semente do gerador (padrão 42): mesma semente, mesma execução
  --trace         imprime o trace do experimento
  --trace-limit N máximo de eventos guardados (padrão 1000)
  --no-counters   desliga os contadores (para medir tempo sem o custo deles)
";

/// A CLI inteira; `main` só a chama. Erros de escrita na saída são ignorados (a CLI não tem a quem reportar).
pub fn run_cli(args: &[String], out: &mut dyn Write, err: &mut dyn Write, registry: &Registry) -> u8 {
    if args.is_empty() || args[0] == "list" {
        list(out, registry);
        return exit::OK;
    }
    if args[0] == "-h" || args[0] == "--help" {
        let _ = write!(out, "{USAGE}");
        return exit::OK;
    }
    let Some(exp) = registry.find(&args[0]) else {
        let _ = writeln!(err, "experimento desconhecido: {:?}\n", args[0]);
        list(err, registry);
        return exit::USAGE;
    };
    let (mut seed, mut trace_limit, mut trace, mut counting) = (42u64, 1000usize, false, true);
    let mut rest = Vec::new();
    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            flag @ ("--seed" | "--trace-limit") => {
                let Some(value) = args.get(i + 1) else {
                    let _ = writeln!(err, "{flag} precisa de um valor");
                    return exit::USAGE;
                };
                let Ok(n) = value.parse::<u64>() else {
                    let _ = writeln!(err, "{flag}: número inválido {value:?}");
                    return exit::USAGE;
                };
                if flag == "--seed" {
                    seed = n;
                } else {
                    trace_limit = n as usize;
                }
                i += 1;
            }
            "--trace" => trace = true,
            "--no-counters" => counting = false,
            "--" => {
                rest.extend_from_slice(&args[i + 1..]);
                break;
            }
            other => rest.push(other.to_string()),
        }
        i += 1;
    }

    let _ = writeln!(out, "▶ {} (seed={seed})", exp.name);
    let mut env = Env {
        out: &mut *out,
        args: rest,
        seed,
        rng: Rng::new(seed),
        counters: Counters::new(counting),
        tracer: Tracer::new(trace, trace_limit),
    };
    let start = Instant::now();
    let result = (exp.run)(&mut env);
    let elapsed = start.elapsed();
    let Env { counters, tracer, .. } = env;
    if let Err(e @ LabError::Pending(_)) = &result {
        let _ = writeln!(out, "⏳ {}: {e}", exp.name);
        return exit::PENDING;
    }
    if !counters.names().is_empty() {
        let _ = write!(out, "── contadores\n{counters}");
    }
    if tracer.enabled() {
        let _ = writeln!(
            out,
            "── trace ({} eventos, {} descartados)",
            tracer.events().len(),
            tracer.dropped()
        );
        for e in tracer.events() {
            let _ = writeln!(out, "  {e}");
        }
    }
    if let Err(e) = result {
        let _ = writeln!(err, "✘ {}: {e}", exp.name);
        return exit::FAILED;
    }
    let _ = writeln!(out, "✔ {}", format_duration(elapsed));
    exit::OK
}

fn list(w: &mut dyn Write, registry: &Registry) {
    let _ = writeln!(w, "{TITLE}: experimentos\n");
    let width = registry
        .all()
        .iter()
        .map(|e| e.name.chars().count())
        .max()
        .unwrap_or(0);
    let status = |step: u32| {
        if step > 0 {
            format!("passo {step}")
        } else {
            "pronto".to_string()
        }
    };
    // Largura calculada: "passo 10" tem 8 caracteres e desalinharia uma coluna fixa de 7.
    let status_width = registry
        .all()
        .iter()
        .map(|e| status(e.step).chars().count())
        .max()
        .unwrap_or(0);
    for e in registry.all() {
        let _ = writeln!(
            w,
            "  {:<width$}  {:<status_width$}  {}",
            e.name,
            status(e.step),
            e.description
        );
    }
    let _ = write!(w, "\n{USAGE}");
}

#[cfg(test)]
mod tests {
    use super::*;

    fn registry() -> Registry {
        Registry::new(vec![
            Experiment {
                name: "ok",
                step: 0,
                description: "conta",
                run: |env| {
                    env.counters.add("draws", 3);
                    let draw = env.rng.next_below(100);
                    env.tracer.event(0, || format!("draw {draw}"));
                    writeln!(env.out, "args: {:?}", env.args)?;
                    Ok(())
                },
            },
            Experiment {
                name: "todo",
                step: 4,
                description: "placeholder",
                run: |_| pending(4),
            },
        ])
        .unwrap()
    }

    fn run(args: &[&str]) -> (u8, String) {
        let args: Vec<String> = args.iter().map(|s| s.to_string()).collect();
        let (mut out, mut err) = (Vec::new(), Vec::new());
        let code = run_cli(&args, &mut out, &mut err, &registry());
        out.extend(err);
        (code, String::from_utf8(out).unwrap())
    }

    #[test]
    fn registry_rejects_duplicates() {
        let e = || Experiment {
            name: "a",
            step: 0,
            description: "",
            run: |_| Ok(()),
        };
        assert!(Registry::new(vec![e(), e()]).is_err());
    }

    #[test]
    fn cli_lists_runs_and_reports_pending() {
        let cases: [(&[&str], u8, &str); 6] = [
            (&[], exit::OK, "todo  passo 4"),
            (&["ok", "--seed", "7", "--trace", "x"], exit::OK, "draw 87"), // SplitMix64(7) % 100 = 87
            (&["ok", "--", "--seed"], exit::OK, "args: [\"--seed\"]"),
            (&["todo"], exit::PENDING, "nasce no passo 4"),
            (&["nada"], exit::USAGE, "desconhecido"),
            (&["ok", "--seed"], exit::USAGE, "precisa de um valor"),
        ];
        for (args, code, want) in cases {
            let (got, out) = run(args);
            assert_eq!(got, code, "lab {args:?}:\n{out}");
            assert!(
                out.contains(want),
                "lab {args:?}: saída\n{out}\nquer conter {want:?}"
            );
        }
    }
}
