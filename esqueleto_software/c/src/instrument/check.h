// Teste de propriedade: roda prop em n casos gerados com rng_new(seed). prop sorteia o próprio caso, confere
// e, se falhar, descreve o caso em msg e devolve false. A falha diz índice e semente, para reproduzir.
#ifndef INSTRUMENT_CHECK_H
#define INSTRUMENT_CHECK_H

#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>

#include "instrument/rng.h"

typedef bool (*check_prop)(rng *r, char *msg, size_t size);

bool check_for_all(uint64_t seed, int n, check_prop prop, FILE *err);

#endif
