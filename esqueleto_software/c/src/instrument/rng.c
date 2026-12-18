#include "instrument/rng.h"

#include <assert.h>

rng rng_new(uint64_t seed) {
    return (rng){.state = seed};
}

uint64_t rng_next(rng *r) {
    r->state += 0x9E3779B97F4A7C15u;
    uint64_t z = r->state;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9u;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBu;
    return z ^ (z >> 31);
}

int rng_int(rng *r, int n) {
    assert(n > 0);
    return (int)(rng_next(r) % (uint64_t)n);
}

double rng_double(rng *r) {
    return (double)(rng_next(r) >> 11) * 0x1.0p-53;
}

void rng_shuffle(rng *r, int *a, int n) {
    for (int i = n - 1; i > 0; i--) {
        int j = rng_int(r, i + 1);
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}
