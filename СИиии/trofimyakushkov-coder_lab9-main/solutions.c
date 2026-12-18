#include "lab9.h"
#include <math.h>
#include <stdlib.h>

// Реализуйте функции lab9. Вариантную часть (SubsetSum / TSP и модель kNN / Ridge)
// пишите только для своего варианта по чётности ISU_ID в variant.h.
// main() писать не нужно: он находится в tests.c и benchmark.c.

/* ============== Часть 1. Кластеризация полным перебором O(k^N) ============= */

double computeClusterCentroid(const double *values, size_t count) {
    // TODO: реализовать computeClusterCentroid
    (void)values;
    (void)count;
    return NAN;
}

double computeClusterVariance(const double *values, size_t count) {
    // TODO: реализовать computeClusterVariance
    (void)values;
    (void)count;
    return NAN;
}

double computeTotalClusterVariance(const struct DoubleArray *clusters, size_t numClusters) {
    // TODO: реализовать computeTotalClusterVariance
    (void)clusters;
    (void)numClusters;
    return NAN;
}

struct ClusterResult *bruteForceCluster(const double *values, size_t count, size_t numClusters) {
    // TODO: реализовать полный перебор разбиений на numClusters непустых кластеров
    (void)values;
    (void)count;
    (void)numClusters;
    return NULL;
}

void freeClusterResult(struct ClusterResult *result) {
    // TODO: реализовать освобождение ClusterResult
    (void)result;
}

/* =============== Часть 1 (вариант). Вторая NP-полная задача ================ */

#if ISU_ID % 2 == 0

int bruteForceSubsetSum(const int *nums, size_t count, long long target, int *outMask) {
    // TODO (чётный ISU_ID): полный перебор O(2^N) непустых подмножеств с суммой target
    (void)nums;
    (void)count;
    (void)target;
    (void)outMask;
    return -1;
}

#else

int bruteForceTsp(const double *distMatrix, size_t n, size_t *outTour, double *outCost) {
    // TODO (нечётный ISU_ID): полный перебор O((N-1)!) гамильтоновых циклов от вершины 0
    (void)distMatrix;
    (void)n;
    (void)outTour;
    (void)outCost;
    return -1;
}

#endif

/* ========= Часть 2 (Hard). Отбор признаков на WineQT (чистый C) ============ */

struct WineDataset *loadWineDataset(const char *filename) {
    // TODO: реализовать чтение CSV (пропуская Id, используя quality как target)
    (void)filename;
    return NULL;
}

void freeWineDataset(struct WineDataset *dataset) {
    // TODO: реализовать освобождение WineDataset
    (void)dataset;
}

double evaluateFeaturesCvMAE(const struct WineDataset *dataset, const int *selectedMask,
                             size_t numFolds) {
    // TODO: реализовать детерминированную K-fold кросс-валидацию:
    //   - чётный ISU_ID:   kNN-регрессия (k = 5) со стандартизацией на train-фолде
    //   - нечётный ISU_ID: линейная Ridge-регрессия (lambda = 1e-4) со стандартизацией на train-фолде
    (void)dataset;
    (void)selectedMask;
    (void)numFolds;
    return NAN;
}

struct FeatureSelectionResult *selectFeaturesBackward(const struct WineDataset *dataset,
                                                      size_t numFolds,
                                                      double maxDegradationRatio) {
    // TODO: реализовать жадное итеративное удаление признаков (Backward Elimination)
    (void)dataset;
    (void)numFolds;
    (void)maxDegradationRatio;
    return NULL;
}

struct FeatureSelectionResult *selectFeaturesBruteForce(const struct WineDataset *dataset,
                                                        size_t numFolds,
                                                        double maxDegradationRatio) {
    // TODO: реализовать полный перебор всех 2^F - 1 непустых подмножеств признаков
    (void)dataset;
    (void)numFolds;
    (void)maxDegradationRatio;
    return NULL;
}

void freeFeatureSelectionResult(struct FeatureSelectionResult *result) {
    // TODO: реализовать освобождение FeatureSelectionResult
    (void)result;
}
