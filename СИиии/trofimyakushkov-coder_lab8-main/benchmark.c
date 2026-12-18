#define _POSIX_C_SOURCE 200809L
#include "lab8.h"
#include <errno.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>

// Шаблон бенчмарка для lab8.
// Собирайте с оптимизацией -O2 (без санитайзера):
//   gcc -O2 -Wall -Wextra -o benchmark solutions.c benchmark.c -lm
//
// Запуск:
//   ./benchmark                       — стандартная серия (1000, 10000, 100000, 1000000)
//   ./benchmark 10000 100             — один размер на случайных данных
//   ./benchmark 10000 100 sorted      — random | sorted | reversed

#define BENCH_MAX_VALUE 100000

enum Distribution {
    DIST_RANDOM = 0,
    DIST_SORTED = 1,
    DIST_REVERSED = 2
};

static double nowMs(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec * 1000.0 + (double)t.tv_nsec * 1e-6;
}

static const char *distName(enum Distribution dist) {
    switch (dist) {
    case DIST_RANDOM:   return "random";
    case DIST_SORTED:   return "sorted";
    case DIST_REVERSED: return "reversed";
    }
    return "random";
}

static enum Distribution parseDist(const char *s) {
    if (strcmp(s, "sorted") == 0) {
        return DIST_SORTED;
    }
    if (strcmp(s, "reversed") == 0) {
        return DIST_REVERSED;
    }
    return DIST_RANDOM;
}

static int *createTestArray(size_t size, enum Distribution dist) {
    int *arr = malloc(size * sizeof(int));
    if (arr == NULL) {
        perror("malloc");
        exit(EXIT_FAILURE);
    }
    for (size_t i = 0; i < size; i++) {
        if (dist == DIST_SORTED) {
            arr[i] = (int)((i * BENCH_MAX_VALUE) / (size > 1 ? size : 1));
        } else if (dist == DIST_REVERSED) {
            size_t rev = size - 1 - i;
            arr[i] = (int)((rev * BENCH_MAX_VALUE) / (size > 1 ? size : 1));
        } else {
            arr[i] = rand() % (BENCH_MAX_VALUE + 1);
        }
    }
    return arr;
}

static int isSorted(const int *arr, size_t n) {
    for (size_t i = 1; i < n; i++) {
        if (arr[i] < arr[i - 1]) {
            return 0;
        }
    }
    return 1;
}

static int cmpInt(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y);
}

static void stdlibQsortWrapper(int *arr, size_t n) {
    qsort(arr, n, sizeof(int), cmpInt);
}

#if ISU_ID % 2 == 0
static void quickSortWrapper(int *arr, size_t n) {
    if (n > 1) {
        quickSort(arr, 0, (int)n - 1);
    }
}

static void countingSortWrapper(int *arr, size_t n) {
    countingSort(arr, n, BENCH_MAX_VALUE);
}
#else
static void mergeSortWrapper(int *arr, size_t n) {
    if (n > 1) {
        mergeSort(arr, 0, (int)n - 1);
    }
}
#endif

static void ensureResultsDir(void) {
    if (mkdir("results", 0755) != 0 && errno != EEXIST) {
        perror("mkdir results");
    }
}

static void measureAndSave(const char *algoName, void (*sortFn)(int *, size_t),
                           size_t size, int iterations, enum Distribution dist) {
    char path[256];
    snprintf(path, sizeof(path), "results/%s_%s_%zu.txt", algoName, distName(dist), size);
    FILE *out = fopen(path, "w");
    if (out == NULL) {
        perror("fopen");
        return;
    }

    double *times = malloc((size_t)iterations * sizeof(double));
    if (times == NULL) {
        fclose(out);
        perror("malloc");
        exit(EXIT_FAILURE);
    }

    double sum = 0.0;
    for (int i = 0; i < iterations; i++) {
        int *arr = createTestArray(size, dist);

        double t0 = nowMs();
        sortFn(arr, size);
        double elapsed = nowMs() - t0;

        if (!isSorted(arr, size)) {
            fprintf(stderr, "ВНИМАНИЕ: %s не отсортировал массив (N=%zu, iter=%d)\n",
                    algoName, size, i);
            free(arr);
            free(times);
            fclose(out);
            return;
        }

        times[i] = elapsed;
        sum += elapsed;
        fprintf(out, "%.6f\n", elapsed);
        free(arr);
    }
    fclose(out);

    double mean = sum / (double)iterations;
    double var = 0.0;
    for (int i = 0; i < iterations; i++) {
        double d = times[i] - mean;
        var += d * d;
    }
    double std = iterations > 1 ? sqrt(var / (double)(iterations - 1)) : 0.0;
    free(times);

    printf("%-16s | %-8s | N=%-8zu | iters=%-3d | %9.4f ± %-8.4f мс -> %s\n",
           algoName, distName(dist), size, iterations, mean, std, path);
}

static void runForSize(size_t size, int iterations, enum Distribution dist, int runQuadratic) {
#if ISU_ID % 2 == 0
    if (runQuadratic) {
        measureAndSave("bubble_sort", bubbleSort, size, iterations, dist);
    }
    measureAndSave("quick_sort", quickSortWrapper, size, iterations, dist);
    measureAndSave("counting_sort", countingSortWrapper, size, iterations, dist);
#else
    if (runQuadratic) {
        measureAndSave("insertion_sort", insertionSort, size, iterations, dist);
    }
    measureAndSave("merge_sort", mergeSortWrapper, size, iterations, dist);
    measureAndSave("radix_sort", radixSort, size, iterations, dist);
#endif
    measureAndSave("stdlib_qsort", stdlibQsortWrapper, size, iterations, dist);
}

int main(int argc, char **argv) {
    // ВАЖНО: srand вызывается один раз в начале программы, а не на каждой итерации!
    srand((unsigned int)time(NULL));
    ensureResultsDir();

    if (argc >= 3) {
        size_t size = (size_t)strtoull(argv[1], NULL, 10);
        int iterations = atoi(argv[2]);
        enum Distribution dist = argc >= 4 ? parseDist(argv[3]) : DIST_RANDOM;
        if (size == 0 || iterations <= 0) {
            fprintf(stderr, "Использование: %s <size> <iterations> [random|sorted|reversed]\n",
                    argv[0]);
            return 1;
        }
        runForSize(size, iterations, dist, 1);
        return 0;
    }

    // Серия экспериментов по умолчанию для случайного массива.
    // Для N = 1 000 000 квадратичная сортировка по умолчанию пропущена,
    // чтобы программа не работала десятки минут (для неё есть экстраполяция в visualize_results.py,
    // или можно запустить явно: ./benchmark 1000000 5).
    printf("Запуск серии бенчмарков (ISU_ID=%d, MAX_VALUE=%d)...\n\n",
           ISU_ID, BENCH_MAX_VALUE);

    const size_t sizes[] = {1000, 10000, 100000, 1000000};
    const int iters[] = {100, 100, 20, 50};
    const int runQuad[] = {1, 1, 1, 0};

    for (size_t i = 0; i < sizeof(sizes) / sizeof(sizes[0]); i++) {
        runForSize(sizes[i], iters[i], DIST_RANDOM, runQuad[i]);
        puts("");
    }

    // Дополнительно: сравнение на отсортированном и обратном массиве для N = 10 000
    runForSize(10000, 30, DIST_SORTED, 1);
    puts("");
    runForSize(10000, 30, DIST_REVERSED, 1);

    // TODO: при желании добавьте сюда замеры других размеров/распределений
    // или вызов своих дополнительных алгоритмов.

    return 0;
}
