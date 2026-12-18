#ifndef LAB9_H
#define LAB9_H

#include "variant.h"
#include <stddef.h>

/* ============== Часть 1. Кластеризация полным перебором O(k^N) ============= */

struct DoubleArray {
    double *data;
    size_t size;
};

struct ClusterResult {
    struct DoubleArray *clusters; // массив из numClusters непустых кластеров
    size_t numClusters;           // количество кластеров (K)
    int *labels;                  // labels[i] в [0..numClusters-1] для values[i]
    size_t count;                 // число элементов исходного массива (N)
    double score;                 // минимальная сумма внутрикластерных дисперсий (SSE)
};

// Вычисляет центр кластера (среднее арифметическое элементов values[0..count-1]).
// При values == NULL, count == 0 или нечисловом элементе (NAN/INF) возвращает NAN.
double computeClusterCentroid(const double *values, size_t count);

// Вычисляет сумму квадратов расстояний от элементов values[0..count-1] до их среднего (SSE).
// При values == NULL, count == 0 или нечисловом элементе (NAN/INF) возвращает NAN.
double computeClusterVariance(const double *values, size_t count);

// Вычисляет общую сумму внутрикластерных дисперсий для массива кластеров clusters[0..numClusters-1].
// При ошибке (NULL, numClusters == 0, пустой кластер или нечисловое значение) возвращает NAN.
double computeTotalClusterVariance(const struct DoubleArray *clusters, size_t numClusters);

// Разбивает values[0..count-1] на numClusters непустых кластеров полным перебором O(k^N),
// минимизируя сумму внутрикластерных дисперсий (SSE).
// При ошибке (values == NULL, count == 0, numClusters == 0, numClusters > count или NAN/INF)
// возвращает NULL. Освобождается через freeClusterResult().
struct ClusterResult *bruteForceCluster(const double *values, size_t count, size_t numClusters);

// Освобождает память, выделенную под ClusterResult (freeClusterResult(NULL) безопасна).
void freeClusterResult(struct ClusterResult *result);

/* =============== Часть 1 (вариант). Вторая NP-полная задача ================ */

#if ISU_ID % 2 == 0
// Чётный ISU_ID: Задача о сумме подмножеств (Subset Sum), полный перебор O(2^N).
// Проверяет, существует ли НЕПУСТОЕ подмножество nums[0..count-1] с суммой target.
// Возвращает 1 (найдено), 0 (не найдено), -1 (ошибка: nums == NULL, count == 0 или count > 30).
// Если outMask != NULL и подмножество найдено, записывает 0/1 в outMask[0..count-1].
int bruteForceSubsetSum(const int *nums, size_t count, long long target, int *outMask);
#else
// Нечётный ISU_ID: Задача коммивояжёра (TSP), полный перебор перестановок O((N-1)!).
// Ищет минимальный гамильтонов цикл от вершины 0 по матрице расстояний distMatrix[n * n].
// Возвращает 0 при успехе, -1 при ошибке (NULL, n == 0, n > 12, отрицательные/NAN веса).
// В outTour (если != NULL) записывает порядок вершин длины n (outTour[0] == 0),
// в outCost (если != NULL) — суммарную длину замкнутого маршрута.
int bruteForceTsp(const double *distMatrix, size_t n, size_t *outTour, double *outCost);
#endif

/* ========= Часть 2 (Hard). Отбор признаков на WineQT (чистый C) ============ */

#define LAB9_WINE_FEATURES 11
#define LAB9_MAX_FEATURE_NAME 64

struct WineDataset {
    double **features;      // матрица признаков [numSamples x numFeatures]
    double *targets;        // вектор целевых значений (quality) длины numSamples
    size_t numSamples;      // число объектов
    size_t numFeatures;     // число признаков
    char **featureNames;    // названия признаков [numFeatures]
};

struct FeatureSelectionResult {
    int *selectedMask;      // маска [numFeatures]: 1 — признак оставлен, 0 — удалён
    size_t selectedCount;   // количество выбранных признаков
    double baselineMAE;     // MAE со всеми признаками
    double finalMAE;        // MAE для итогового подмножества признаков
    int *removalOrder;      // индексы удалённых признаков в порядке удаления (длины removalCount)
    double *maeHistory;     // MAE после каждого шага удаления (длины removalCount)
    size_t removalCount;    // число выполненных удалений
};

// Загружает датасет из CSV (например, "data/WineQT.csv").
// Поддерживает окончания строк \n и \r\n. Столбец "Id" (если есть) игнорируется;
// столбец "quality" (или последний столбец до Id) используется как target, остальные — features.
// При ошибке возвращает NULL. Освобождается через freeWineDataset().
struct WineDataset *loadWineDataset(const char *filename);

// Освобождает память датасета (freeWineDataset(NULL) безопасна).
void freeWineDataset(struct WineDataset *dataset);

// Оценивает MAE модели по детерминированной K-кратной кросс-валидации (numFolds >= 2)
// только по выбранным признакам (selectedMask[j] != 0).
// Разбиение на фолды: фолд f (0 <= f < numFolds) — непрерывный диапазон
// [f * numSamples / numFolds, (f + 1) * numSamples / numFolds).
// Стандартизация (среднее и СКО с ddof = 0) вычисляется строго на train-части фолда.
// Модель по варианту:
//   - Чётный ISU_ID:   kNN-регрессия (k = min(5, trainSize), Евклидово расстояние).
//   - Нечётный ISU_ID: линейная Ridge-регрессия (lambda = 1e-4 на веса признаков,
//                      решение нормальных уравнений методом Гаусса).
// При ошибке (NULL, numFolds < 2, numFolds > numSamples, ни один признак не выбран) -> NAN.
double evaluateFeaturesCvMAE(const struct WineDataset *dataset, const int *selectedMask,
                             size_t numFolds);

// Жадное итеративное удаление признаков (Backward Elimination, O(F^2)):
// на каждом шаге удаляет признак, дающий минимальную MAE, пока MAE <= baselineMAE * (1 + maxDegradationRatio)
// и остаётся > 1 признака. При ошибке (NULL, numFolds < 2, maxDegradationRatio < 0) -> NULL.
struct FeatureSelectionResult *selectFeaturesBackward(const struct WineDataset *dataset,
                                                      size_t numFolds,
                                                      double maxDegradationRatio);

// Полный перебор всех 2^F - 1 непустых подмножеств признаков (O(2^F)):
// выбирает подмножество с наименьшим числом признаков среди тех, у кого
// MAE <= baselineMAE * (1 + maxDegradationRatio) (при равенстве — с минимальной MAE).
// При ошибке или numFeatures > 20 -> NULL.
struct FeatureSelectionResult *selectFeaturesBruteForce(const struct WineDataset *dataset,
                                                        size_t numFolds,
                                                        double maxDegradationRatio);

// Освобождает FeatureSelectionResult (freeFeatureSelectionResult(NULL) безопасна).
void freeFeatureSelectionResult(struct FeatureSelectionResult *result);

#endif
