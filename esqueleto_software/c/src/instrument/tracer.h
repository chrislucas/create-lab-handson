// Guarda eventos (um por linha, indentados pela profundidade) até um limite; o resto vai para "descartados".
// Toda função aceita NULL (desligado). Num laço quente, teste o ponteiro antes de montar os argumentos.
#ifndef INSTRUMENT_TRACER_H
#define INSTRUMENT_TRACER_H

#include <stdio.h>

typedef struct tracer tracer;

tracer *tracer_new(int limit); // limit <= 0 vira 1000
void tracer_free(tracer *t);
void tracer_event(tracer *t, int depth, const char *fmt, ...) __attribute__((format(printf, 3, 4)));
int tracer_count(const tracer *t);
int tracer_dropped(const tracer *t);
const char *tracer_get(const tracer *t, int i);
void tracer_print(const tracer *t, FILE *out);

#endif
