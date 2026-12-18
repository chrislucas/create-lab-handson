#include "instrument/counters.h"

#include <pthread.h>
#include <stdlib.h>
#include <string.h>

enum { MAX_COUNTERS = 64, MAX_NAME = 48 };

struct counters {
    pthread_mutex_t mu;
    int size;
    struct {
        char name[MAX_NAME];
        long value;
    } item[MAX_COUNTERS];
};

counters *counters_new(void) {
    counters *c = calloc(1, sizeof *c);
    if (!c) abort();
    pthread_mutex_init(&c->mu, NULL);
    return c;
}

void counters_free(counters *c) {
    if (!c) return;
    pthread_mutex_destroy(&c->mu);
    free(c);
}

// Índice de name; se não existe e insert, abre espaço mantendo a ordem alfabética. Chame com o mutex travado.
static int find(counters *c, const char *name, int insert) {
    int i = 0;
    while (i < c->size && strcmp(c->item[i].name, name) < 0)
        i++;
    if (i < c->size && strcmp(c->item[i].name, name) == 0) return i;
    if (!insert) return -1;
    if (c->size == MAX_COUNTERS || strlen(name) >= MAX_NAME) {
        fprintf(stderr, "counters: limite estourado com \"%s\"\n", name);
        abort();
    }
    memmove(&c->item[i + 1], &c->item[i], (size_t)(c->size - i) * sizeof c->item[0]);
    c->size++;
    strcpy(c->item[i].name, name);
    c->item[i].value = 0;
    return i;
}

void counters_add(counters *c, const char *name, long n) {
    if (!c) return;
    pthread_mutex_lock(&c->mu);
    c->item[find(c, name, 1)].value += n;
    pthread_mutex_unlock(&c->mu);
}

void counters_inc(counters *c, const char *name) {
    counters_add(c, name, 1);
}

long counters_get(counters *c, const char *name) {
    if (!c) return 0;
    pthread_mutex_lock(&c->mu);
    int i = find(c, name, 0);
    long v = i < 0 ? 0 : c->item[i].value;
    pthread_mutex_unlock(&c->mu);
    return v;
}

int counters_size(counters *c) {
    return c ? c->size : 0;
}

void counters_print(counters *c, FILE *out) {
    if (!c) return;
    int width = 0;
    for (int i = 0; i < c->size; i++) {
        int len = (int)strlen(c->item[i].name);
        if (len > width) width = len;
    }
    for (int i = 0; i < c->size; i++)
        fprintf(out, "  %-*s %ld\n", width, c->item[i].name, c->item[i].value);
}
