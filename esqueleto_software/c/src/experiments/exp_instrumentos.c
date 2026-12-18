// Ordena uma permutação por inserção só para exercitar os instrumentos.
#include <stdlib.h>

#include "experiments/experiments.h"
#include "instrument/bench.h"

static void print_array(FILE *out, const char *label, const int *a, int n) {
    fprintf(out, "%s [", label);
    for (int i = 0; i < n; i++)
        fprintf(out, "%s%d", i ? " " : "", a[i]);
    fprintf(out, "]\n");
}

static void insertion_sort(int *a, int n, counters *c, tracer *t) {
    for (int i = 1; i < n; i++) {
        for (int j = i; j > 0; j--) {
            counters_inc(c, "comparisons");
            if (a[j - 1] <= a[j]) break;
            int x = a[j - 1];
            a[j - 1] = a[j];
            a[j] = x;
            counters_inc(c, "swaps");
            tracer_event(t, 1, "troca %d↔%d (%d e %d)", j - 1, j, a[j - 1], a[j]);
        }
    }
}

typedef struct {
    rng r;
    int a[1000];
} sort_case;

static uint64_t sort_1000(void *arg) {
    sort_case *s = arg;
    for (int i = 0; i < 1000; i++)
        s->a[i] = rng_int(&s->r, 1000000);
    insertion_sort(s->a, 1000, NULL, NULL);
    return (uint64_t)s->a[500];
}

int exp_instrumentos(lab_env *env) {
    int n = (int)lab_arg(env, 0, 8);
    if (n < 1 || n > 100000) {
        fprintf(env->out, "tamanho inválido (1 a 100000)\n");
        return LAB_FAILED;
    }
    int *a = calloc((size_t)n, sizeof *a);
    if (!a) return LAB_FAILED;
    for (int i = 0; i < n; i++)
        a[i] = i;
    rng_shuffle(&env->rng, a, n);
    if (n <= 20) print_array(env->out, "entrada:", a, n);
    insertion_sort(a, n, env->counters, env->tracer);
    if (n <= 20) print_array(env->out, "saída:  ", a, n);
    free(a);

    sort_case s = {.r = rng_new(env->seed)};
    bench_stats b = bench_measure("insertion sort n=1000", 3, 10, sort_1000, &s);
    bench_print(&b, env->out);
    return LAB_OK;
}
