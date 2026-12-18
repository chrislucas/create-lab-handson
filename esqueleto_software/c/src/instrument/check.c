#include "instrument/check.h"

bool check_for_all(uint64_t seed, int n, check_prop prop, FILE *err) {
    rng r = rng_new(seed);
    for (int i = 0; i < n; i++) {
        char msg[512] = "";
        if (!prop(&r, msg, sizeof msg)) {
            fprintf(err, "propriedade falhou no caso %d (seed=%llu): %s\n", i, (unsigned long long)seed, msg);
            return false;
        }
    }
    return true;
}
