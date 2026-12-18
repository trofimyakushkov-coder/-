#define _POSIX_C_SOURCE 200809L
#include "lab9.h"
#include <errno.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>

// Бенчмарк для lab9.
// Сборка с оптимизацией -O2 (без санитайзера):
//   gcc -O2 -Wall -Wextra -o benchmark solutions.c benchmark.c -lm
// Запуск:
//   ./benchmark

static double nowMs(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec * 1000.0 + (double)t.tv_nsec * 1e-6;
}

static void ensureResultsDir(void) {
    if (mkdir("results", 0755) != 0 && errno != EEXIST) {
        perror("mkdir results");
        exit(EXIT_FAILURE);
    }
}

static void benchmarkClustering(void) {
    ensureResultsDir();
    puts("=== 1. Кластеризация полным перебором O(k^N) ===");

    const size_t ks[] = {2, 3, 4};
    const size_t maxNForK[] = {16, 12, 10};
    const int iterations = 5;

    srand(2026);
    for (size_t ki = 0; ki < sizeof(ks) / sizeof(ks[0]); ki++) {
        size_t k = ks[ki];
        for (size_t n = k + 2; n <= maxNForK[ki]; n++) {
            char path[128];
            snprintf(path, sizeof(path), "results/cluster_k%zu_n%zu.txt", k, n);
            FILE *out = fopen(path, "w");
            if (out == NULL) {
                perror(path);
                exit(EXIT_FAILURE);
            }

            double *arr = malloc(n * sizeof(double));
            if (arr == NULL) {
                perror("malloc");
                exit(EXIT_FAILURE);
            }

            double totalMs = 0.0;
            for (int iter = 0; iter < iterations; iter++) {
                for (size_t i = 0; i < n; i++) {
                    arr[i] = (double)(rand() % 1000) / 10.0;
                }
                double t0 = nowMs();
                struct ClusterResult *res = bruteForceCluster(arr, n, k);
                double t1 = nowMs();
                double ms = t1 - t0;
                if (res == NULL) {
                    fprintf(stderr, "bruteForceCluster вернул NULL для n=%zu, k=%zu\n", n, k);
                    exit(EXIT_FAILURE);
                }
                freeClusterResult(res);
                totalMs += ms;
                fprintf(out, "%.6f\n", ms);
            }

            fclose(out);
            free(arr);
            double avg = totalMs / (double)iterations;
            printf("k=%zu | N=%2zu | avg=%10.4f ms -> %s\n", k, n, avg, path);
            if (avg > 1500.0) {
                printf("  (остановка роста N для k=%zu: превышен порог 1.5 с на прогон)\n", k);
                break;
            }
        }
    }
}

static void benchmarkVariantNpTask(void) {
    ensureResultsDir();
#if ISU_ID % 2 == 0
    puts("\n=== 2. Задача Subset Sum (чётный ISU_ID), O(2^N) ===");
    const int iterations = 5;
    for (size_t n = 10; n <= 24; n += 2) {
        char path[128];
        snprintf(path, sizeof(path), "results/np_subset_sum_n%zu.txt", n);
        FILE *out = fopen(path, "w");
        if (out == NULL) {
            perror(path);
            exit(EXIT_FAILURE);
        }
        int *nums = malloc(n * sizeof(int));
        int *mask = malloc(n * sizeof(int));
        double totalMs = 0.0;
        for (int iter = 0; iter < iterations; iter++) {
            for (size_t i = 0; i < n; i++) {
                nums[i] = (rand() % 100) + 1;
            }
            // Недостижимая сумма заставляет перебрать все 2^N состояний (худший случай)
            long long target = -1;
            double t0 = nowMs();
            int found = bruteForceSubsetSum(nums, n, target, mask);
            double t1 = nowMs();
            if (found != 0) {
                fprintf(stderr, "Неожиданный результат bruteForceSubsetSum\n");
                exit(EXIT_FAILURE);
            }
            double ms = t1 - t0;
            totalMs += ms;
            fprintf(out, "%.6f\n", ms);
        }
        fclose(out);
        free(nums);
        free(mask);
        printf("SubsetSum | N=%2zu | avg=%10.4f ms -> %s\n", n, totalMs / iterations, path);
    }
#else
    puts("\n=== 2. Задача коммивояжёра TSP (нечётный ISU_ID), O((N-1)!) ===");
    const int iterations = 3;
    for (size_t n = 5; n <= 10; n++) {
        char path[128];
        snprintf(path, sizeof(path), "results/np_tsp_n%zu.txt", n);
        FILE *out = fopen(path, "w");
        if (out == NULL) {
            perror(path);
            exit(EXIT_FAILURE);
        }
        double *dist = malloc(n * n * sizeof(double));
        size_t *tour = malloc(n * sizeof(size_t));
        double totalMs = 0.0;
        for (int iter = 0; iter < iterations; iter++) {
            for (size_t i = 0; i < n; i++) {
                dist[i * n + i] = 0.0;
                for (size_t j = i + 1; j < n; j++) {
                    double w = 1.0 + (double)(rand() % 100);
                    dist[i * n + j] = w;
                    dist[j * n + i] = w;
                }
            }
            double cost = 0.0;
            double t0 = nowMs();
            int rc = bruteForceTsp(dist, n, tour, &cost);
            double t1 = nowMs();
            if (rc != 0) {
                fprintf(stderr, "Ошибка bruteForceTsp\n");
                exit(EXIT_FAILURE);
            }
            double ms = t1 - t0;
            totalMs += ms;
            fprintf(out, "%.6f\n", ms);
        }
        fclose(out);
        free(dist);
        free(tour);
        printf("TSP | N=%2zu | avg=%10.4f ms -> %s\n", n, totalMs / iterations, path);
    }
#endif
}

static void benchmarkWineFeatureSelection(void) {
    ensureResultsDir();
    puts("\n=== 3. Отбор признаков на WineQT.csv (5-fold CV, порог +10% MAE) ===");

    struct WineDataset *ds = loadWineDataset("data/WineQT.csv");
    if (ds == NULL) {
        fprintf(stderr, "Не удалось загрузить data/WineQT.csv\n");
        exit(EXIT_FAILURE);
    }
    printf("Загружен WineQT: %zu объектов, %zu признаков\n", ds->numSamples, ds->numFeatures);

    double t0 = nowMs();
    struct FeatureSelectionResult *bw = selectFeaturesBackward(ds, 5, 0.10);
    double t1 = nowMs();
    if (bw == NULL) {
        fprintf(stderr, "selectFeaturesBackward вернул NULL\n");
        exit(EXIT_FAILURE);
    }

    printf("Backward Elimination: %.2f ms\n", t1 - t0);
    printf("  Базовая MAE (все %zu признаков): %.6f\n", ds->numFeatures, bw->baselineMAE);

    FILE *out = fopen("results/feature_selection_mae.txt", "w");
    if (out == NULL) {
        perror("results/feature_selection_mae.txt");
        exit(EXIT_FAILURE);
    }
    fprintf(out, "%zu %.6f baseline\n", ds->numFeatures, bw->baselineMAE);
    for (size_t i = 0; i < bw->removalCount; i++) {
        size_t remaining = ds->numFeatures - 1 - i;
        int idx = bw->removalOrder[i];
        printf("  Удалён '%s' -> осталось %zu, MAE = %.6f\n",
               ds->featureNames[idx], remaining, bw->maeHistory[i]);
        fprintf(out, "%zu %.6f %s\n", remaining, bw->maeHistory[i], ds->featureNames[idx]);
    }
    fclose(out);

    printf("Итого отобрано %zu признаков (MAE = %.6f):\n", bw->selectedCount, bw->finalMAE);
    for (size_t j = 0; j < ds->numFeatures; j++) {
        if (bw->selectedMask[j]) {
            printf("  - %s\n", ds->featureNames[j]);
        }
    }

    // Сравнение с полным перебором подмножеств O(2^F) на первых 250 строках (или всём датасете)
    struct WineDataset sub = *ds;
#if ISU_ID % 2 == 0
    sub.numSamples = ds->numSamples < 250 ? ds->numSamples : 250; // kNN: ускоряем полный перебор 2^11
#endif
    double tb0 = nowMs();
    struct FeatureSelectionResult *bf = selectFeaturesBruteForce(&sub, 5, 0.10);
    double tb1 = nowMs();
    if (bf != NULL) {
        printf("\nПолный перебор 2^%zu подмножеств (на N=%zu): %.2f ms\n",
               sub.numFeatures, sub.numSamples, tb1 - tb0);
        printf("  Базовая MAE: %.6f -> минимум признаков: %zu (MAE = %.6f)\n",
               bf->baselineMAE, bf->selectedCount, bf->finalMAE);
        for (size_t j = 0; j < sub.numFeatures; j++) {
            if (bf->selectedMask[j]) {
                printf("  * %s\n", sub.featureNames[j]);
            }
        }
        freeFeatureSelectionResult(bf);
    }

    freeFeatureSelectionResult(bw);
    freeWineDataset(ds);
}

int main(void) {
    benchmarkClustering();
    benchmarkVariantNpTask();
    benchmarkWineFeatureSelection();
    return 0;
}
