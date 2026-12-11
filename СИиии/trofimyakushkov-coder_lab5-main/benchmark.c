#include "lab5.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Бенчмарк пишете вы (раздел 6 README). Для каждого датасета:
//   1. загрузить данные (время загрузки — отдельно);
//   2. для seed = 1..10 (или больше) разбить 75/25 через splitCollection,
//      вызвать prepare*, классифицировать весь test через predictKnn
//      для k = 1, 3, 5, 7, 9 и замерить время;
//   3. посчитать computeMetrics на каждом запуске и вывести mean ± std
//      (computeMeanStd) по всем запускам, а также использованные seed.
// Функции коллекции, kNN и датасетов берутся из solutions.c.


#define RUNS 10
#define K_COUNT 5

static const size_t kValues[K_COUNT] = {1, 3, 5, 7, 9};

typedef struct {
    double accuracy;
    double precision;
    double recall;
    double f1;
    double totalTime;
    double objectTime;
} RunResult;

typedef struct {
    const char *name;
    const char *path;
    Collection *(*load)(const char *);
    int (*prepare)(const Collection *, const Collection *);
    double (*distance)(const void *, const void *);
    int (*getClass)(const void *);
    void (*freeItem)(void *);
} Dataset;

static double getTime(void) {
    return (double)clock() / CLOCKS_PER_SEC;
}

static void printAverage(const char *metric, const double *values) {
    double mean, std;
    if (computeMeanStd(values, RUNS, &mean, &std) == 0) {
        printf("  %-12s %.6f +/- %.6f\n", metric, mean, std);
    }
}

static int runDataset(const Dataset *dataset) {
    printf("\n========================================\n");
    printf("Датасет: %s\n", dataset->name);
    printf("========================================\n");
    double loadStart = getTime();
    Collection *data = dataset->load(dataset->path);
    double loadTime = getTime() - loadStart;
    if (data == NULL) {
        printf("Ошибка загрузки: %s\n", dataset->path);
        return -1;
    }
    printf("Объектов загружено: %zu\n", data->size);
    printf("Время загрузки: %.6f сек.\n", loadTime);
    RunResult results[K_COUNT][RUNS];
    for (size_t run = 0; run < RUNS; run++) {
        unsigned long long seed = run + 1;
        Collection *train = NULL;
        Collection *test = NULL;
        if (splitCollection(data, 0.75, seed,
                            dataset->getClass, &train, &test) != 0) {
            printf("Ошибка разбиения, seed=%llu\n", seed);
            freeList(train, NULL);
            freeList(test, NULL);
            freeList(data, dataset->freeItem);
            return -1;
        }
        if (dataset->prepare(train, test) != 0) {
            printf("Ошибка подготовки данных\n");
            freeList(train, NULL);
            freeList(test, NULL);
            freeList(data, dataset->freeItem);
            return -1;
        }
        printf("Seed %llu: train=%zu, test=%zu\n",
               seed, train->size, test->size);
        if (test->size == 0) {
            printf("Тестовая выборка пуста\n");
            freeList(train, NULL);
            freeList(test, NULL);
            freeList(data, dataset->freeItem);
            return -1;
        }
        int *actual = malloc(test->size * sizeof(int));
        int *predicted = malloc(test->size * sizeof(int));
        if (actual == NULL || predicted == NULL) {
            free(actual);
            free(predicted);
            freeList(train, NULL);
            freeList(test, NULL);
            freeList(data, dataset->freeItem);
            return -1;
        }
        size_t index = 0;
        const struct ListNode *node = test->head;
        while (node != NULL) {
            actual[index++] = dataset->getClass(node->item);
            node = node->next;
        }
        for (size_t ki = 0; ki < K_COUNT; ki++) {
            size_t k = kValues[ki];
            double start = getTime();
            node = test->head;
            index = 0;
            while (node != NULL) {
                predicted[index++] = predictKnn(
                    train, node->item, k,
                    dataset->distance, dataset->getClass
                );
                node = node->next;
            }
            double elapsed = getTime() - start;
            for (size_t i = 0; i < test->size; i++) {
                if (predicted[i] < 0) {
                    printf("Ошибка классификации\n");
                    free(actual);
                    free(predicted);
                    freeList(train, NULL);
                    freeList(test, NULL);
                    freeList(data, dataset->freeItem);
                    return -1;
                }
            }
            struct Metrics metrics =
                computeMetrics(actual, predicted, test->size);
            results[ki][run].accuracy = metrics.accuracy;
            results[ki][run].precision = metrics.precision;
            results[ki][run].recall = metrics.recall;
            results[ki][run].f1 = metrics.f1;
            results[ki][run].totalTime = elapsed;
            results[ki][run].objectTime = elapsed / test->size;
        }
        free(actual);
        free(predicted);
        freeList(train, NULL);
        freeList(test, NULL);
    }
    printf("\nРезультаты (среднее +/- стандартное отклонение):\n");
    for (size_t ki = 0; ki < K_COUNT; ki++) {
        double accuracy[RUNS];
        double precision[RUNS];
        double recall[RUNS];
        double f1[RUNS];
        double totalTime[RUNS];
        double objectTime[RUNS];
        for (size_t run = 0; run < RUNS; run++) {
            accuracy[run] = results[ki][run].accuracy;
            precision[run] = results[ki][run].precision;
            recall[run] = results[ki][run].recall;
            f1[run] = results[ki][run].f1;
            totalTime[run] = results[ki][run].totalTime;
            objectTime[run] = results[ki][run].objectTime;
        }
        printf("\n--- k = %zu ---\n", kValues[ki]);
        printAverage("Accuracy", accuracy);
        printAverage("Precision", precision);
        printAverage("Recall", recall);
        printAverage("F1", f1);
        printAverage("Время всего", totalTime);
        printAverage("Время на объект", objectTime);
    }
    freeList(data, dataset->freeItem);
    return 0;
}

int main(void) {
    Dataset datasets[] = {
        {
            "Pokemon",
            "data/pokemon.csv",
            loadPokemon,
            preparePokemon,
            pokemonDistance,
            pokemonClass,
            freePokemon
        },
        {
            "Speed Dating",
            "data/speed_dating.csv",
            loadSpeedDating,
            prepareSpeedDating,
            speedDatingDistance,
            speedDatingClass,
            freeSpeedDating
        },
        {
            "Students",
            "data/student.csv",
            loadStudents,
            prepareStudents,
            studentDistance,
            studentClass,
            freeStudent
        }
    };
    size_t count = sizeof(datasets) / sizeof(datasets[0]);
    for (size_t i = 0; i < count; i++) {
        if (runDataset(&datasets[i]) != 0) {
            printf("\nБенчмарк остановлен из-за ошибки.\n");
            return 1;
        }
    }
    return 0;
}
