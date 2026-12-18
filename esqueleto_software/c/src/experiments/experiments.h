#ifndef EXPERIMENTS_H
#define EXPERIMENTS_H

#include "lab/lab.h"

// O registro da CLI, na ordem da listagem; termina com {NULL}.
extern const experiment EXPERIMENTS[];

// Um arquivo por experimento (exp_<nome>.c): placeholder até o passo em que nasce.
int exp_instrumentos(lab_env *env);
int exp_exemplo(lab_env *env); // TODO(passo 1): troque pelos experimentos do lab

#endif
