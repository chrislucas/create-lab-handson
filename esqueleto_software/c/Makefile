# make run EXP=<experimento> ARGS="--seed 7 --trace"     make test T=<trecho do nome>
EXP  ?= instrumentos
ARGS ?=
T    ?=
CMD  ?= make lint test

# Compila em paralelo, com uma linha por arquivo. V=1 mostra os comandos inteiros.
ifeq ($(MAKELEVEL),0)
MAKEFLAGS += -j$(shell getconf _NPROCESSORS_ONLN) --no-print-directory
endif
Q := $(if $(V),,@)

CC       ?= cc
STD      ?= c17
OPT      ?= -O1 -g
WARN     := -Wall -Wextra -Wpedantic -Wshadow -Wstrict-prototypes -Wvla -Werror
CPPFLAGS += -Isrc -Itests
CFLAGS   += -std=$(STD) $(OPT) $(WARN) $(SAN)
LDLIBS   += -lpthread -lm
ifeq ($(shell uname -s),Linux)
CPPFLAGS += -D_GNU_SOURCE
LDLIBS   += -ldl -lrt
endif

# Cada configuração (normal, asan, tsan) tem a sua pasta: trocar de uma para outra não recompila tudo.
BUILD ?= build
SRCS  := $(filter-out src/main.c,$(shell find src -name '*.c' | sort))
TESTS := $(shell find tests -name '*.c' | sort)
OBJS  := $(SRCS:%.c=$(BUILD)/%.o)
TOBJS := $(TESTS:%.c=$(BUILD)/%.o)

.PHONY: all list run test lint fmt bench asan tsan linux linux-image linux-shell clean
all: $(BUILD)/lab $(BUILD)/run_tests

# Alvos e variáveis próprios deste lab (bibliotecas, programas extras). Opcional.
-include lab.mk

$(BUILD)/%.o: %.c
	@mkdir -p $(@D)
	$(if $(V),,@echo "  CC  $<")
	$(Q)$(CC) $(CPPFLAGS) $(CFLAGS) -MMD -MP -c $< -o $@

$(BUILD)/lab: $(BUILD)/src/main.o $(OBJS)
	$(Q)$(CC) $(CFLAGS) $^ -o $@ $(LDFLAGS) $(LDLIBS)

$(BUILD)/run_tests: $(TOBJS) $(OBJS)
	$(Q)$(CC) $(CFLAGS) $^ -o $@ $(LDFLAGS) $(LDLIBS)

-include $(shell find $(BUILD) -name '*.d' 2>/dev/null)

list: $(BUILD)/lab
	@$(BUILD)/lab

run: $(BUILD)/lab
	@$(BUILD)/lab $(EXP) $(ARGS)

# Cada teste roda num processo filho com limite de tempo: segfault e deadlock viram FAIL com o motivo.
test: $(BUILD)/run_tests $(TEST_DEPS)
	@$(BUILD)/run_tests $(T)

# Os avisos já são erros na compilação; aqui entra o analisador estático (caminhos, vazamentos, NULL).
# Incremental: só reanalisa o que mudou. Sem clang, fica só a compilação.
CLANG := $(shell command -v clang)
LINTS := $(SRCS:%.c=$(BUILD)/%.lint) $(BUILD)/src/main.lint
lint: $(BUILD)/lab $(BUILD)/run_tests $(if $(CLANG),$(LINTS))

$(BUILD)/%.lint: %.c $(BUILD)/%.o
	$(Q)clang --analyze --analyzer-output text -Xclang -analyzer-werror $(CPPFLAGS) -std=$(STD) $<
	@touch $@

# No macOS o clang-format vem com o Xcode, mas fora do PATH.
CLANG_FORMAT ?= $(shell command -v clang-format || xcrun -f clang-format 2>/dev/null)
fmt:
	@$(or $(CLANG_FORMAT),clang-format) -i $(shell find src tests -name '*.[ch]')

# Medir sempre com otimização.
bench:
	@$(MAKE) -s BUILD=build/release OPT="-O2 -DNDEBUG" run

asan:
	@$(MAKE) -s BUILD=build/asan SAN="-fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer" test

# setarch -R (Linux): sem o sorteio de endereços, que faz o TSan do gcc parar em "unexpected memory mapping".
tsan:
	@$(shell command -v setarch && echo -R) $(MAKE) -s BUILD=build/tsan SAN="-fsanitize=thread -fno-omit-frame-pointer" test

# Linux num contêiner descartável: o projeto entra por tar (funciona fora da $$HOME) e nada volta para o disco.
IMAGE   := handson-c:1
DOCKER  := docker run --rm -i --init --cap-add SYS_PTRACE --security-opt seccomp=unconfined
TAR     := COPYFILE_DISABLE=1 tar --no-xattrs -cf - --exclude ./build .
linux-image:
	@docker image inspect $(IMAGE) >/dev/null 2>&1 || docker build -t $(IMAGE) docker

linux: linux-image
	@$(TAR) | $(DOCKER) $(IMAGE) sh -c 'tar -xf - && $(CMD)'

linux-shell: linux-image
	@id=$$(docker run -d --init --cap-add SYS_PTRACE --security-opt seccomp=unconfined $(IMAGE) sleep infinity); \
	$(TAR) | docker exec -i $$id tar -xf - ; docker exec -it $$id bash; docker rm -f $$id >/dev/null

clean:
	rm -rf build
