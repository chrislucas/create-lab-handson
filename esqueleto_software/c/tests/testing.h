// Mini-framework de teste do lab. TEST(nome) { … } se registra sozinho (construtor): não há lista para
// editar. Cada teste roda num processo filho com limite de tempo: crash e deadlock viram FAIL com o motivo, e
// um teste não suja o estado do outro. Filtro: make test T=<trecho>. Limite: TEST_TIMEOUT=<s> (padrão 10).
#ifndef TESTING_H
#define TESTING_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct test_case {
    const char *name, *file;
    int line;
    void (*fn)(void);
    struct test_case *next;
} test_case;

void test_register(test_case *t);
_Noreturn void test_fail(const char *file, int line, const char *fmt, ...)
    __attribute__((format(printf, 3, 4)));
_Noreturn void test_skip(const char *reason);

#define TEST(id)                                                             \
    static void test_##id(void);                                             \
    static test_case case_##id = {#id, __FILE__, __LINE__, test_##id, NULL}; \
    __attribute__((constructor)) static void register_##id(void) {           \
        test_register(&case_##id);                                           \
    }                                                                        \
    static void test_##id(void)

#define SKIP(reason) test_skip(reason)
#define FAIL(...) test_fail(__FILE__, __LINE__, __VA_ARGS__)
#define ASSERT(cond)                                                       \
    do {                                                                   \
        if (!(cond)) test_fail(__FILE__, __LINE__, "esperava: %s", #cond); \
    } while (0)
#define ASSERT_INT(got, want)                                                              \
    do {                                                                                   \
        long long g_ = (long long)(got), w_ = (long long)(want);                           \
        if (g_ != w_) test_fail(__FILE__, __LINE__, "%s = %lld, quer %lld", #got, g_, w_); \
    } while (0)
#define ASSERT_STR(got, want)                                                                        \
    do {                                                                                             \
        const char *g_ = (got), *w_ = (want);                                                        \
        if (!g_ || strcmp(g_, w_) != 0)                                                              \
            test_fail(__FILE__, __LINE__, "%s = \"%s\", quer \"%s\"", #got, g_ ? g_ : "(null)", w_); \
    } while (0)
#define ASSERT_CONTAINS(text, part)                                                          \
    do {                                                                                     \
        const char *t_ = (text), *p_ = (part);                                               \
        if (!t_ || !strstr(t_, p_))                                                          \
            test_fail(__FILE__, __LINE__, "não contém \"%s\":\n%s", p_, t_ ? t_ : "(null)"); \
    } while (0)

// Captura o que fn(out, arg) escreve; devolve uma string alocada.
char *test_capture(void (*fn)(FILE *out, void *arg), void *arg);

#endif
