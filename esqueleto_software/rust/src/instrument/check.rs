use super::Rng;
use std::fmt::Debug;

/// Teste de propriedade mínimo: gera `n` casos com `Rng::new(seed)` e confere `property` em cada um. Na
/// primeira falha, entra em pânico dizendo o índice, a semente e o caso. Uso típico: comparar o algoritmo com
/// um oráculo de força bruta em entradas pequenas.
pub fn for_all<T: Debug>(
    seed: u64,
    n: usize,
    mut generator: impl FnMut(&mut Rng) -> T,
    mut property: impl FnMut(&T) -> Result<(), String>,
) {
    let mut rng = Rng::new(seed);
    for i in 0..n {
        let case = generator(&mut rng);
        if let Err(e) = property(&case) {
            panic!("propriedade falhou no caso {i} (seed={seed}): {e}\ncaso: {case:?}");
        }
    }
}
