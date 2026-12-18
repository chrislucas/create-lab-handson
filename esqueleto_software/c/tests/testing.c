#include "testing.h"

#include <errno.h>
#include <signal.h>
#include <stdarg.h>
#include <sys/wait.h>
#include <unistd.h>

#include "instrument/bench.h"

enum { EXIT_FAILED = 101, EXIT_SKIPPED = 102 };

static test_case *first;

void test_register(test_case *t) {
    test_case **p = &first;
    while (*p) {
        int c = strcmp((*p)->file, t->file);
        if (c > 0 || (c == 0 && (*p)->line > t->line)) break;
        p = &(*p)->next;
    }
    t->next = *p;
    *p = t;
}

void test_fail(const char *file, int line, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    printf("    %s:%d: ", file, line);
    vprintf(fmt, ap);
    printf("\n");
    va_end(ap);
    fflush(stdout);
    _exit(EXIT_FAILED);
}

void test_skip(const char *reason) {
    printf("    pulado: %s\n", reason);
    fflush(stdout);
    _exit(EXIT_SKIPPED);
}

char *test_capture(void (*fn)(FILE *, void *), void *arg) {
    char *text = NULL;
    size_t size = 0;
    FILE *f = open_memstream(&text, &size);
    if (!f) FAIL("open_memstream: %s", strerror(errno));
    fn(f, arg);
    fclose(f);
    return text;
}

int main(int argc, char **argv) {
    const char *filter = argc > 1 ? argv[1] : "";
    const char *limit = getenv("TEST_TIMEOUT");
    unsigned timeout = limit ? (unsigned)atoi(limit) : 10;
    int passed = 0, failed = 0, skipped = 0;
    for (test_case *t = first; t; t = t->next) {
        if (!strstr(t->name, filter) && !strstr(t->file, filter)) continue;
        fflush(stdout);
        uint64_t start = bench_now_ns();
        pid_t pid = fork();
        if (pid < 0) {
            perror("fork");
            return 1;
        }
        if (pid == 0) {
            setpgid(0, 0); // processos que o teste criar e esquecer morrem junto com o grupo
            signal(SIGALRM, SIG_DFL);
            alarm(timeout);
            t->fn();
            fflush(NULL);
            exit(0); // exit, não _exit: o LeakSanitizer confere vazamentos na saída
        }
        setpgid(pid, pid);
        int status;
        while (waitpid(pid, &status, 0) < 0 && errno == EINTR) {
        }
        kill(-pid, SIGKILL);
        double s = (double)(bench_now_ns() - start) / 1e9;
        if (WIFEXITED(status) && WEXITSTATUS(status) == 0) {
            passed++;
            printf("--- PASS: %s (%.2fs)\n", t->name, s);
        } else if (WIFEXITED(status) && WEXITSTATUS(status) == EXIT_SKIPPED) {
            skipped++;
            printf("--- SKIP: %s\n", t->name);
        } else {
            failed++;
            printf("--- FAIL: %s (%.2fs)", t->name, s);
            if (WIFSIGNALED(status) && WTERMSIG(status) == SIGALRM)
                printf(" passou de %u s: deadlock ou laço infinito?", timeout);
            else if (WIFSIGNALED(status))
                printf(" sinal %d (%s)", WTERMSIG(status), strsignal(WTERMSIG(status)));
            else if (WEXITSTATUS(status) != EXIT_FAILED)
                printf(" saída %d", WEXITSTATUS(status));
            printf("\n");
        }
    }
    printf("%s %d passaram, %d falharam", failed ? "FAIL" : "ok", passed, failed);
    if (skipped) printf(", %d pulados", skipped);
    printf("\n");
    return failed || passed + skipped == 0;
}
