// Mede fn(arg): warmup execuções descartadas, depois runs medidas. Compare versões na mesma máquina e com
// `make bench` (-O2); diferença menor que o espalhamento não é diferença.
#ifndef INSTRUMENT_BENCH_H
#define INSTRUMENT_BENCH_H

#include <stdint.h>
#include <stdio.h>

typedef struct {
    const char *name;
    int runs;
    uint64_t min, median, mean, max; // nanossegundos
} bench_stats;

// fn devolve um valor qualquer, guardado num volatile para o compilador não eliminar a chamada.
bench_stats bench_measure(const char *name, int warmup, int runs, uint64_t (*fn)(void *arg), void *arg);
void bench_print(const bench_stats *s, FILE *out);
uint64_t bench_now_ns(void); // relógio monotônico
// "412 ns", "3.1 µs", "25.4 ms", "1.20 s" em buf (devolve buf).
const char *bench_format_ns(uint64_t ns, char *buf, int size);

#endif
