// Contadores por nome (alocações, trocas, syscalls…). Contar é determinístico; tempo não.
// Toda função aceita NULL (instrumento desligado): não faz nada. Seguro entre threads.
#ifndef INSTRUMENT_COUNTERS_H
#define INSTRUMENT_COUNTERS_H

#include <stdio.h>

typedef struct counters counters;

counters *counters_new(void);
void counters_free(counters *c);
void counters_add(counters *c, const char *name, long n);
void counters_inc(counters *c, const char *name);
long counters_get(counters *c, const char *name);
int counters_size(counters *c);
// Uma linha por contador, em ordem alfabética, alinhada.
void counters_print(counters *c, FILE *out);

#endif
