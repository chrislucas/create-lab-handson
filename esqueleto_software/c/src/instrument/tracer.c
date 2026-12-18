#include "instrument/tracer.h"

#include <pthread.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>

struct tracer {
    pthread_mutex_t mu;
    int limit, count, dropped;
    char **events;
};

tracer *tracer_new(int limit) {
    tracer *t = calloc(1, sizeof *t);
    if (!t) abort();
    t->limit = limit > 0 ? limit : 1000;
    t->events = calloc((size_t)t->limit, sizeof *t->events);
    if (!t->events) abort();
    pthread_mutex_init(&t->mu, NULL);
    return t;
}

void tracer_free(tracer *t) {
    if (!t) return;
    for (int i = 0; i < t->count; i++)
        free(t->events[i]);
    free(t->events);
    pthread_mutex_destroy(&t->mu);
    free(t);
}

void tracer_event(tracer *t, int depth, const char *fmt, ...) {
    if (!t) return;
    pthread_mutex_lock(&t->mu);
    if (t->count == t->limit) {
        t->dropped++;
        pthread_mutex_unlock(&t->mu);
        return;
    }
    char buf[512];
    int indent = depth * 2;
    if (indent < 0) indent = 0;
    if (indent > 80) indent = 80;
    memset(buf, ' ', (size_t)indent);
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf + indent, sizeof buf - (size_t)indent, fmt, ap);
    va_end(ap);
    char *copy = strdup(buf);
    if (!copy) abort();
    t->events[t->count++] = copy;
    pthread_mutex_unlock(&t->mu);
}

int tracer_count(const tracer *t) {
    return t ? t->count : 0;
}
int tracer_dropped(const tracer *t) {
    return t ? t->dropped : 0;
}
const char *tracer_get(const tracer *t, int i) {
    return t && i >= 0 && i < t->count ? t->events[i] : NULL;
}

void tracer_print(const tracer *t, FILE *out) {
    for (int i = 0; i < tracer_count(t); i++)
        fprintf(out, "  %s\n", t->events[i]);
}
