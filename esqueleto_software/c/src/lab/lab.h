// Contrato dos experimentos, registro e CLI. É instrumento: pronto no esqueleto, não é o assunto do lab.
#ifndef LAB_LAB_H
#define LAB_LAB_H

#include <stdint.h>
#include <stdio.h>

#include "instrument/counters.h"
#include "instrument/rng.h"
#include "instrument/tracer.h"

#define LAB_TITLE "Lab Kit"

// Códigos de saída da CLI (iguais nos esqueletos de todas as linguagens).
enum { LAB_OK = 0, LAB_FAILED = 1, LAB_USAGE = 2, LAB_PENDING = 3 };

// O que um experimento recebe: saída, argumentos e instrumentos já configurados pela CLI.
typedef struct {
    FILE *out;
    int argc;
    char **argv; // argumentos do experimento (sem o nome dele)
    uint64_t seed;
    rng rng;
    counters *counters; // NULL com --no-counters
    tracer *tracer;     // NULL sem --trace
    int pending_step;
} lab_env;

typedef struct {
    const char *name;
    int step; // passo do GUIA em que nasce; 0 = pronto no esqueleto
    const char *description;
    int (*run)(lab_env *env); // LAB_OK, LAB_FAILED ou o retorno de lab_pending
} experiment;

// Placeholder: `return lab_pending(env, 3);` faz a CLI dizer o passo e sair com 3.
int lab_pending(lab_env *env, int step);
// Argumento i como inteiro, ou def se não veio ou não é número.
long lab_arg(const lab_env *env, int i, long def);
// A CLI inteira; main.c só a chama. exps termina com {NULL}.
int lab_main(int argc, char **argv, FILE *out, FILE *err, const experiment *exps);

#endif
