#include "experiments/experiments.h"

#include <stddef.h>

const experiment EXPERIMENTS[] = {
    {"instrumentos", 0, "demonstra contadores, trace, gerador e benchmark", exp_instrumentos},
    {"exemplo", 1, "placeholder do primeiro experimento", exp_exemplo},
    {NULL, 0, NULL, NULL},
};
