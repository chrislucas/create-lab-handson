/// SplitMix64: pequeno, rápido e IGUAL nos esqueletos Go, Java, Kotlin e Rust do kit. Mesma semente, mesma
/// sequência em qualquer linguagem: dá para gerar um caso num lado e reproduzir no outro. Não é criptográfico.
#[derive(Debug, Clone)]
pub struct Rng {
    state: u64,
}

impl Rng {
    pub fn new(seed: u64) -> Self {
        Rng { state: seed }
    }

    pub fn next_u64(&mut self) -> u64 {
        self.state = self.state.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.state;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }

    /// Inteiro em [0, n). Usa resto (o mesmo das outras linguagens).
    pub fn next_below(&mut self, n: usize) -> usize {
        assert!(n > 0, "n deve ser > 0");
        (self.next_u64() % n as u64) as usize
    }

    /// Número em [0, 1).
    pub fn next_f64(&mut self) -> f64 {
        (self.next_u64() >> 11) as f64 * (1.0 / (1u64 << 53) as f64)
    }

    /// Fisher–Yates, de trás para a frente.
    pub fn shuffle<T>(&mut self, a: &mut [T]) {
        for i in (1..a.len()).rev() {
            let j = self.next_below(i + 1);
            a.swap(i, j);
        }
    }
}
