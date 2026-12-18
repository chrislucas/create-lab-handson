#include "instrument/bench.h"
#include "instrument/check.h"
#include "instrument/counters.h"
#include "instrument/rng.h"
#include "instrument/tracer.h"
#include "testing.h"

// Vetores do SplitMix64: os mesmos nos testes dos esqueletos das outras linguagens.
TEST(rng_matches_splitmix64_vectors) {
    rng r = rng_new(0);
    ASSERT(rng_next(&r) == 0xE220A8397B1DCDAFu);
    ASSERT(rng_next(&r) == 0x6E789E6AA1B965F4u);
    ASSERT(rng_next(&r) == 0x06C45D188009454Fu);
    r = rng_new(7);
    const int draws[] = {87, 4, 46, 3, 74};
    for (int i = 0; i < 5; i++)
        ASSERT_INT(rng_int(&r, 100), draws[i]);
    int a[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
    const int want[] = {0, 9, 5, 8, 6, 4, 7, 2, 1, 3};
    r = rng_new(42);
    rng_shuffle(&r, a, 10);
    for (int i = 0; i < 10; i++)
        ASSERT_INT(a[i], want[i]);
}

static void print_counters(FILE *out, void *arg) {
    counters_print(arg, out);
}
static void print_tracer(FILE *out, void *arg) {
    tracer_print(arg, out);
}

TEST(counters_sort_names_and_accept_null) {
    counters *c = counters_new();
    counters_inc(c, "b");
    counters_add(c, "a", 41);
    counters_inc(c, "a");
    ASSERT_INT(counters_get(c, "a"), 42);
    char *text = test_capture(print_counters, c);
    ASSERT_STR(text, "  a 42\n  b 1\n");
    free(text);
    counters_free(c);
    counters_inc(NULL, "x"); // desligado: no-op
    ASSERT_INT(counters_get(NULL, "x"), 0);
}

TEST(tracer_indents_and_limits) {
    tracer *t = tracer_new(2);
    tracer_event(t, 0, "raiz");
    tracer_event(t, 2, "folha %d", 1);
    tracer_event(t, 1, "descartado");
    char *text = test_capture(print_tracer, t);
    ASSERT_STR(text, "  raiz\n      folha 1\n");
    ASSERT_INT(tracer_dropped(t), 1);
    free(text);
    tracer_free(t);
    tracer_event(NULL, 0, "nada");
}

static uint64_t count_calls(void *arg) {
    return (uint64_t)++*(int *)arg;
}

TEST(bench_orders_stats) {
    int calls = 0;
    bench_stats s = bench_measure("soma", 2, 5, count_calls, &calls);
    ASSERT_INT(calls, 7);
    ASSERT(s.min <= s.median && s.median <= s.max);
}

static bool below_ten(rng *r, char *msg, size_t size) {
    int n = rng_int(r, 10);
    snprintf(msg, size, "n=%d", n);
    return n >= 0 && n < 10;
}
static bool never_nine(rng *r, char *msg, size_t size) {
    int n = rng_int(r, 10);
    snprintf(msg, size, "n=%d", n);
    return n != 9;
}
static void run_never_nine(FILE *out, void *arg) {
    *(bool *)arg = check_for_all(3, 200, never_nine, out);
}

TEST(check_for_all_reports_seed_and_case) {
    ASSERT(check_for_all(1, 200, below_ten, stdout));
    bool ok = true;
    char *text = test_capture(run_never_nine, &ok);
    ASSERT(!ok);
    ASSERT_CONTAINS(text, "seed=3");
    ASSERT_CONTAINS(text, "n=9");
    free(text);
}
