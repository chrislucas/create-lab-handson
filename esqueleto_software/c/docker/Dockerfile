# Linux com as ferramentas do livro (gcc, clang, gdb, valgrind, strace, binutils). Uma imagem para todos os labs em C.
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential clang gdb valgrind strace ltrace file procps cmake ninja-build pkg-config \
      python3 libcmocka-dev libclang-rt-dev ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
