#include "lab/lab.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>

#include "instrument/bench.h"

static const char *const USAGE =
    "uso:\n"
    "  lab                                   lista os experimentos\n"
    "  lab <experimento> [opções] [-- args]  roda um experimento\n"
    "\n"
    "opções:\n"
    "  --seed N        semente do gerador (padrão 42): mesma semente, mesma execução\n"
    "  --trace         imprime o trace do experimento\n"
    "  --trace-limit N máximo de eventos guardados (padrão 1000)\n"
    "  --no-counters   desliga os contadores (para medir tempo sem o custo deles)\n";

int lab_pending(lab_env *env, int step) {
    env->pending_step = step;
    return LAB_PENDING;
}

static int parse_u64(const char *s, uint64_t *out) {
    char *end;
    errno = 0;
    unsigned long long v = strtoull(s, &end, 10);
    if (*s == '\0' || *s == '-' || *end != '\0' || errno) return 0;
    *out = v;
    return 1;
}

long lab_arg(const lab_env *env, int i, long def) {
    if (i >= env->argc) return def;
    char *end;
    long v = strtol(env->argv[i], &end, 10);
    return *env->argv[i] == '\0' || *end != '\0' ? def : v;
}

static void list(FILE *out, const experiment *exps) {
    int width = 0;
    for (const experiment *e = exps; e->name; e++)
        if ((int)strlen(e->name) > width) width = (int)strlen(e->name);
    fprintf(out, "%s: experimentos\n\n", LAB_TITLE);
    for (const experiment *e = exps; e->name; e++) {
        char status[32] = "pronto";
        if (e->step > 0) snprintf(status, sizeof status, "passo %d", e->step);
        fprintf(out, "  %-*s  %-8s  %s\n", width, e->name, status, e->description);
    }
    fprintf(out, "\n%s", USAGE);
}

static const experiment *find(const experiment *exps, const char *name) {
    for (const experiment *e = exps; e->name; e++)
        if (strcmp(e->name, name) == 0) return e;
    return NULL;
}

int lab_main(int argc, char **argv, FILE *out, FILE *err, const experiment *exps) {
    if (argc < 2 || strcmp(argv[1], "list") == 0) {
        list(out, exps);
        return LAB_OK;
    }
    if (strcmp(argv[1], "-h") == 0 || strcmp(argv[1], "--help") == 0) {
        fputs(USAGE, out);
        return LAB_OK;
    }
    const experiment *exp = find(exps, argv[1]);
    if (!exp) {
        fprintf(err, "experimento desconhecido: \"%s\"\n\n", argv[1]);
        list(err, exps);
        return LAB_USAGE;
    }

    lab_env env = {.out = out, .seed = 42};
    int trace = 0, use_counters = 1;
    uint64_t trace_limit = 1000;
    char **args = calloc((size_t)argc, sizeof *args);
    if (!args) return LAB_FAILED;
    for (int i = 2; i < argc; i++) {
        const char *a = argv[i];
        int is_seed = strcmp(a, "--seed") == 0;
        if (is_seed || strcmp(a, "--trace-limit") == 0) {
            if (i + 1 >= argc || !parse_u64(argv[i + 1], is_seed ? &env.seed : &trace_limit)) {
                fprintf(err, "%s precisa de um valor inteiro\n", a);
                free(args);
                return LAB_USAGE;
            }
            i++;
        } else if (strcmp(a, "--trace") == 0) {
            trace = 1;
        } else if (strcmp(a, "--no-counters") == 0) {
            use_counters = 0;
        } else if (strcmp(a, "--") == 0) {
            while (++i < argc)
                args[env.argc++] = argv[i];
        } else {
            args[env.argc++] = argv[i];
        }
    }
    env.argv = args;
    env.rng = rng_new(env.seed);
    if (use_counters) env.counters = counters_new();
    if (trace) env.tracer = tracer_new(trace_limit > 1000000 ? 1000000 : (int)trace_limit);

    fprintf(out, "▶ %s (seed=%llu)\n", exp->name, (unsigned long long)env.seed);
    fflush(out); // um experimento que faz fork() não pode herdar o buffer cheio
    uint64_t start = bench_now_ns();
    int code = exp->run(&env);
    uint64_t elapsed = bench_now_ns() - start;

    if (code == LAB_PENDING) {
        fprintf(out, "⏳ %s: pendente: nasce no passo %d do GUIA.md\n", exp->name, env.pending_step);
    } else {
        if (counters_size(env.counters) > 0) {
            fprintf(out, "── contadores\n");
            counters_print(env.counters, out);
        }
        if (env.tracer) {
            fprintf(out, "── trace (%d eventos, %d descartados)\n", tracer_count(env.tracer),
                    tracer_dropped(env.tracer));
            tracer_print(env.tracer, out);
        }
        char buf[32];
        if (code == LAB_OK)
            fprintf(out, "✔ %s\n", bench_format_ns(elapsed, buf, sizeof buf));
        else
            fprintf(err, "✘ %s: falhou\n", exp->name);
    }
    counters_free(env.counters);
    tracer_free(env.tracer);
    free(args);
    return code;
}
