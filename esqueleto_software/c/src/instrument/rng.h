// SplitMix64: pequeno, rápido e IGUAL nos esqueletos de todas as linguagens do kit.
// Mesma semente, mesma sequência. Não é criptográfico.
#ifndef INSTRUMENT_RNG_H
#define INSTRUMENT_RNG_H

#include <stdint.h>

typedef struct {
    uint64_t state;
} rng;

rng rng_new(uint64_t seed);
uint64_t rng_next(rng *r);
// Inteiro em [0, n), n > 0. Usa resto (viés desprezível para n pequeno).
int rng_int(rng *r, int n);
// Número em [0, 1).
double rng_double(rng *r);
// Fisher–Yates, de trás para a frente.
void rng_shuffle(rng *r, int *a, int n);

#endif
