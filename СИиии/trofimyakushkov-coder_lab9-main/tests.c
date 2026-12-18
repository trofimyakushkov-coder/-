#include "lab9.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Это только открытые примеры. Закрытые тесты проверяют гораздо больше — дописывайте свои.

static void testClusteringExample(void) {
    double arr[] = {1.0, 2.0, 3.0, 10.0, 11.0, 12.0};
    assert(fabs(computeClusterCentroid(arr, 3) - 2.0) < 1e-9);
    assert(fabs(computeClusterVariance(arr, 3) - 2.0) < 1e-9);

    struct ClusterResult *res = bruteForceCluster(arr, 6, 2);
    assert(res != NULL);
    assert(res->numClusters == 2);
    assert(res->count == 6);
    assert(fabs(res->score - 4.0) < 1e-9);
    assert(res->labels[0] == res->labels[1] && res->labels[1] == res->labels[2]);
    assert(res->labels[3] == res->labels[4] && res->labels[4] == res->labels[5]);
    assert(res->labels[0] != res->labels[3]);
    assert(fabs(computeTotalClusterVariance(res->clusters, res->numClusters) - 4.0) < 1e-9);
    freeClusterResult(res);

    assert(bruteForceCluster(NULL, 6, 2) == NULL);
    assert(bruteForceCluster(arr, 3, 4) == NULL);
}

static void testVariantTaskExample(void) {
#if ISU_ID % 2 == 0
    int nums[] = {3, 34, 4, 12, 5, 2};
    int mask[6] = {0};
    assert(bruteForceSubsetSum(nums, 6, 9, mask) == 1);
    long long sum = 0;
    size_t chosen = 0;
    for (size_t i = 0; i < 6; i++) {
        if (mask[i]) {
            sum += nums[i];
            chosen++;
        }
    }
    assert(chosen > 0 && sum == 9);
    assert(bruteForceSubsetSum(nums, 6, 100, NULL) == 0);

    int pos[] = {1, 2, 3};
    assert(bruteForceSubsetSum(pos, 3, 0, NULL) == 0); // подмножество должно быть непустым
#else
    double dist[4 * 4] = {
        0.0, 10.0, 15.0, 20.0,
        10.0, 0.0, 35.0, 25.0,
        15.0, 35.0, 0.0, 30.0,
        20.0, 25.0, 30.0, 0.0
    };
    size_t tour[4] = {0};
    double cost = 0.0;
    assert(bruteForceTsp(dist, 4, tour, &cost) == 0);
    assert(tour[0] == 0);
    assert(fabs(cost - 80.0) < 1e-9); // 0 -> 1 -> 3 -> 2 -> 0 (10 + 25 + 30 + 15 = 80)
#endif
}

static void testWineAndFeatureSelectionExample(void) {
    struct WineDataset *ds = loadWineDataset("data/WineQT.csv");
    assert(ds != NULL);
    assert(ds->numSamples == 1143);
    assert(ds->numFeatures == LAB9_WINE_FEATURES);
    assert(strcmp(ds->featureNames[0], "fixed acidity") == 0);
    assert(strcmp(ds->featureNames[ds->numFeatures - 1], "alcohol") == 0);

    int allMask[LAB9_WINE_FEATURES];
    for (size_t j = 0; j < ds->numFeatures; j++) {
        allMask[j] = 1;
    }
    double fullMae = evaluateFeaturesCvMAE(ds, allMask, 5);
    assert(!isnan(fullMae) && fullMae > 0.0 && fullMae < 1.5);

    // Используем первые 150 строк для быстрого примера отбора признаков
    struct WineDataset slice = *ds;
    slice.numSamples = 150;
    struct FeatureSelectionResult *bw = selectFeaturesBackward(&slice, 5, 0.10);
    assert(bw != NULL);
    assert(bw->selectedCount >= 1 && bw->selectedCount <= ds->numFeatures);
    assert(bw->finalMAE <= bw->baselineMAE * 1.10 + 1e-9);
    freeFeatureSelectionResult(bw);
    freeWineDataset(ds);

    // Синтетический мини-CSV с 2 полезными и 2 шумовыми признаками для проверки brute-force
    const char *tmpCsv = "/tmp/lab9_open_synth.csv";
    FILE *fp = fopen(tmpCsv, "w");
    assert(fp != NULL);
    fprintf(fp, "x0,x1,noise1,noise2,quality\n");
    for (int i = 0; i < 80; i++) {
        double x0 = (double)(i % 5) - 2.0;
        double x1 = (double)((i / 5) % 4) - 1.5;
        double n1 = (double)((i * 7) % 13);
        double n2 = (double)((i * 11) % 17);
        double y = 12.0 * x0 - 8.0 * x1 + 5.0;
        fprintf(fp, "%.4f,%.4f,%.4f,%.4f,%.4f\n", x0, x1, n1, n2, y);
    }
    fclose(fp);

    struct WineDataset *synth = loadWineDataset(tmpCsv);
    assert(synth != NULL && synth->numFeatures == 4);
    struct FeatureSelectionResult *bf = selectFeaturesBruteForce(synth, 5, 0.10);
    assert(bf != NULL);
    assert(bf->selectedMask[0] == 1 && bf->selectedMask[1] == 1);
    assert(bf->selectedCount <= 2);
    freeFeatureSelectionResult(bf);
    freeWineDataset(synth);
    remove(tmpCsv);
}

int main(void) {
    testClusteringExample();
    testVariantTaskExample();
    testWineAndFeatureSelectionExample();
    puts("Открытые тесты lab9 пройдены");
    return 0;
}
