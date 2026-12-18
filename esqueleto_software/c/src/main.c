// Comando lab: lista e roda os experimentos do laboratório.
#include "experiments/experiments.h"

int main(int argc, char **argv) {
    return lab_main(argc, argv, stdout, stderr, EXPERIMENTS);
}
