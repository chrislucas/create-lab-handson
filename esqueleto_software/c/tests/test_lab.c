#include "experiments/experiments.h"
#include "testing.h"

static int exp_ok(lab_env *env) {
    tracer_event(env->tracer, 0, "draw %d", rng_int(&env->rng, 100));
    fprintf(env->out, "args:");
    for (int i = 0; i < env->argc; i++)
        fprintf(env->out, " %s", env->argv[i]);
    fprintf(env->out, "\n");
    return LAB_OK;
}
static int exp_todo(lab_env *env) {
    return lab_pending(env, 4);
}

static const experiment FAKES[] = {
    {"ok", 0, "conta", exp_ok}, {"todo", 4, "placeholder", exp_todo}, {NULL, 0, NULL, NULL}};

typedef struct {
    const experiment *exps;
    char *argv[8];
    int code;
} cli_call;

static void call(FILE *out, void *arg) {
    cli_call *c = arg;
    int argc = 0;
    while (c->argv[argc])
        argc++;
    c->code = lab_main(argc, c->argv, out, out, c->exps);
}

TEST(cli_exit_codes_and_options) {
    static const struct {
        char *argv[8];
        int code;
        const char *want;
    } cases[] = {
        {{"lab"}, LAB_OK, "todo  passo 4"},
        {{"lab", "ok", "--seed", "7", "--trace", "x"}, LAB_OK, "draw 87"}, // SplitMix64(7) % 100
        {{"lab", "ok", "--", "--seed"}, LAB_OK, "args: --seed"},
        {{"lab", "todo"}, LAB_PENDING, "nasce no passo 4"},
        {{"lab", "nada"}, LAB_USAGE, "desconhecido"},
        {{"lab", "ok", "--seed"}, LAB_USAGE, "precisa de um valor"},
    };
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        cli_call c = {.exps = FAKES};
        memcpy(c.argv, cases[i].argv, sizeof c.argv);
        char *text = test_capture(call, &c);
        ASSERT_INT(c.code, cases[i].code);
        ASSERT_CONTAINS(text, cases[i].want);
        free(text);
    }
}

TEST(registry_has_unique_names_and_valid_placeholders) {
    for (const experiment *e = EXPERIMENTS; e->name; e++) {
        ASSERT(e->run && e->description);
        for (const experiment *f = e + 1; f->name; f++)
            ASSERT(strcmp(e->name, f->name) != 0);
    }
}

TEST(instrumentos_matches_other_languages) {
    cli_call c = {.exps = EXPERIMENTS, .argv = {"lab", "instrumentos", "--seed", "42", "1000"}};
    char *text = test_capture(call, &c);
    ASSERT_INT(c.code, LAB_OK);
    ASSERT_CONTAINS(text, "comparisons 252248");
    free(text);
}
