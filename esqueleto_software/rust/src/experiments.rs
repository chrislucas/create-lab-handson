//! Registro da CLI. No esqueleto, cada experimento do lab é um placeholder que aponta o passo do GUIA em que
//! nasce; "instrumentos" mostra os instrumentos prontos.
use crate::instrument::{BenchOptions, Counters, Rng, Tracer, measure};
use crate::lab::{Env, Experiment, LabError, Registry, pending};

pub fn registry() -> Registry {
    Registry::new(vec![
        Experiment {
            name: "instrumentos",
            step: 0,
            description: "demonstra contadores, trace, gerador e benchmark",
            run: instruments,
        },
        // TODO(passo 1): troque pelos experimentos do lab, cada um com pending(<passo>) até o passo dele.
        Experiment {
            name: "exemplo",
            step: 1,
            description: "placeholder do primeiro experimento",
            run: |_| pending(1),
        },
    ])
    .expect("registro válido")
}

/// Ordena uma permutação pequena por inserção só para exercitar os instrumentos.
fn instruments(env: &mut Env) -> Result<(), LabError> {
    let n = match env.args.first() {
        Some(s) => s
            .parse()
            .map_err(|_| LabError::Failed(format!("tamanho inválido {s:?}")))?,
        None => 8usize,
    };
    let mut a: Vec<i64> = (0..n as i64).collect();
    env.rng.shuffle(&mut a);
    writeln!(env.out, "entrada: {a:?}")?;
    insertion_sort(&mut a, &mut env.counters, &mut env.tracer);
    writeln!(env.out, "saída:   {a:?}")?;

    let mut input = vec![0i64; 1000];
    let mut rng = Rng::new(env.seed);
    let (mut off_c, mut off_t) = (Counters::off(), Tracer::off());
    let stats = measure("insertion sort n=1000", BenchOptions::default(), || {
        for x in input.iter_mut() {
            *x = rng.next_below(1_000_000) as i64;
        }
        insertion_sort(&mut input, &mut off_c, &mut off_t);
        input[0]
    });
    writeln!(env.out, "{stats}")?;
    Ok(())
}

fn insertion_sort(a: &mut [i64], c: &mut Counters, tr: &mut Tracer) {
    for i in 1..a.len() {
        for j in (1..=i).rev() {
            c.inc("comparisons");
            if a[j - 1] <= a[j] {
                break;
            }
            a.swap(j - 1, j);
            c.inc("swaps");
            tr.event(1, || format!("troca {}↔{} → {:?}", j - 1, j, a));
        }
    }
}
