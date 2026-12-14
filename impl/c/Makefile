CC ?= cc
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Werror -pedantic

build/run_vectors: c3l.c c3l.h tests/run_vectors.c
	mkdir -p build
	$(CC) $(CFLAGS) -o $@ c3l.c tests/run_vectors.c

.PHONY: test clean
test: build/run_vectors
	./build/run_vectors tests/vectors.txt

clean:
	rm -rf build
