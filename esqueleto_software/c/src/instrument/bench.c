#include "instrument/bench.h"

#include <stdlib.h>
#include <time.h>

static volatile uint64_t sink;

uint64_t bench_now_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000u + (uint64_t)ts.tv_nsec;
}

static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return (x > y) - (x < y);
}

bench_stats bench_measure(const char *name, int warmup, int runs, uint64_t (*fn)(void *), void *arg) {
    if (warmup < 0) warmup = 3;
    if (runs <= 0) runs = 10;
    for (int i = 0; i < warmup; i++)
        sink = fn(arg);
    uint64_t *d = calloc((size_t)runs, sizeof *d);
    if (!d) abort();
    uint64_t total = 0;
    for (int i = 0; i < runs; i++) {
        uint64_t start = bench_now_ns();
        sink = fn(arg);
        d[i] = bench_now_ns() - start;
        total += d[i];
    }
    qsort(d, (size_t)runs, sizeof *d, cmp_u64);
    bench_stats s = {name, runs, d[0], d[runs / 2], total / (uint64_t)runs, d[runs - 1]};
    free(d);
    return s;
}

const char *bench_format_ns(uint64_t ns, char *buf, int size) {
    double v = (double)ns;
    if (ns < 1000)
        snprintf(buf, (size_t)size, "%llu ns", (unsigned long long)ns);
    else if (ns < 1000000)
        snprintf(buf, (size_t)size, "%.1f µs", v / 1e3);
    else if (ns < 1000000000)
        snprintf(buf, (size_t)size, "%.1f ms", v / 1e6);
    else
        snprintf(buf, (size_t)size, "%.2f s", v / 1e9);
    return buf;
}

void bench_print(const bench_stats *s, FILE *out) {
    char a[32], b[32], c[32], d[32];
    fprintf(out, "%s: mediana %s (min %s, média %s, max %s, %d execuções)\n", s->name,
            bench_format_ns(s->median, a, sizeof a), bench_format_ns(s->min, b, sizeof b),
            bench_format_ns(s->mean, c, sizeof c), bench_format_ns(s->max, d, sizeof d), s->runs);
}
