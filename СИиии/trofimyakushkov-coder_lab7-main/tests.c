#include "lab7.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Это только открытые примеры. Закрытые тесты проверяют гораздо больше — дописывайте свои.

static size_t exampleHashStr(const void *key) {
    const unsigned char *s = key;
    size_t h = 5381;
    while (*s) {
        h = ((h << 5) + h) + *s++;
    }
    return h;
}

static int exampleEqStr(const void *a, const void *b) {
    return strcmp((const char *)a, (const char *)b) == 0;
}

static void testHashTableExample(void) {
    struct HashTable *ht = htCreate(4, exampleHashStr, exampleEqStr, NULL, NULL);
    assert(ht != NULL);
    assert(htSize(ht) == 0);

    int a = 10, b = 20, a2 = 99;
    assert(htSet(ht, "alpha", &a) == 0);
    assert(htSet(ht, "beta", &b) == 0);
    assert(htSize(ht) == 2);
    assert(htContains(ht, "alpha") == 1);
    assert(htContains(ht, "gamma") == 0);
    assert(*(int *)htGet(ht, "alpha") == 10);

    // Обновление существующего ключа
    assert(htSet(ht, "alpha", &a2) == 0);
    assert(htSize(ht) == 2);
    assert(*(int *)htGet(ht, "alpha") == 99);

    // Удаление возвращает value, не освобождая его
    int *removed = htRemove(ht, "alpha");
    assert(removed == &a2);
    assert(htContains(ht, "alpha") == 0);
    assert(htSize(ht) == 1);

    htFree(ht);
}

static void testPart1Examples(void) {
    // 1. Label Encoding
    const char *colors[] = {"red", "blue", "red", "green"};
    size_t uniq = 0;
    int *encoded = labelEncode(colors, 4, &uniq);
    assert(encoded != NULL && uniq == 3);
    assert(encoded[0] == 0 && encoded[1] == 1 && encoded[2] == 0 && encoded[3] == 2);
    free(encoded);

    // 2. Word Count (топ-3)
    const char *words[] = {"cat", "dog", "cat", "bird", "dog", "cat"};
    struct WordFreq top[3];
    int nTop = wordCountTop(words, 6, top, 3);
    assert(nTop == 3);
    assert(strcmp(top[0].word, "cat") == 0 && top[0].count == 3);
    assert(strcmp(top[1].word, "dog") == 0 && top[1].count == 2);
    assert(strcmp(top[2].word, "bird") == 0 && top[2].count == 1);

    // 3. Очистка от дубликатов
    const char *raw[] = {"u1", "u2", "u1", "u3", "u2"};
    size_t dedupCount = 0;
    const char **clean = deduplicateStrings(raw, 5, &dedupCount);
    assert(clean != NULL && dedupCount == 3);
    assert(strcmp(clean[0], "u1") == 0);
    assert(strcmp(clean[1], "u2") == 0);
    assert(strcmp(clean[2], "u3") == 0);
    free(clean);

    // 4. Data Leakage check
    const char *trainIds[] = {"id_1", "id_2", "id_3"};
    const char *testIds[] = {"id_4", "id_2", "id_5", "id_1"};
    assert(countDataLeakage(trainIds, 3, testIds, 4) == 2);

    // 5. Target Encoding (среднее по категории)
    const char *cats[] = {"A", "B", "A", "B"};
    double vals[] = {10.0, 20.0, 30.0, 40.0};
    size_t catCount = 0;
    struct CategoryMean *means = targetEncodeMean(cats, vals, 4, &catCount);
    assert(means != NULL && catCount == 2);
    assert(strcmp(means[0].category, "A") == 0 && fabs(means[0].mean - 20.0) < 1e-9);
    assert(strcmp(means[1].category, "B") == 0 && fabs(means[1].mean - 30.0) < 1e-9);
    free(means);
}

static void testPart2ClusteringExample(void) {
    struct Point2D points[] = {
        {0.0, 0.0}, {0.3, 0.2}, {0.1, 0.4}, {0.4, 0.1},
        {10.0, 10.0}, {10.2, 10.3}, {10.4, 10.1}, {10.1, 10.4},
        {50.0, 50.0}
    };
    int truth[] = {0, 0, 0, 0, 1, 1, 1, 1, -1};

    struct LinearDbscan *lin = fitLinearDbscan(points, 9, 1.0, 3);
    assert(lin != NULL && lin->numClusters == 2);
    assert(lin->labels[8] == -1);
    assert(predictLinearDbscan(lin, (struct Point2D){0.2, 0.2}) == lin->labels[0]);
    assert(predictLinearDbscan(lin, (struct Point2D){30.0, 30.0}) == -1);

    struct HashDbscan *hash = fitHashDbscan(points, 9, 1.0, 1.5, 3);
    assert(hash != NULL && hash->numClusters == 2);
    assert(hash->labels[8] == -1);
    assert(predictHashDbscan(hash, (struct Point2D){0.2, 0.2}) == hash->labels[0]);
    assert(predictHashDbscan(hash, (struct Point2D){30.0, 30.0}) == -1);

    double ari = computeAdjustedRandIndex(truth, hash->labels, 9);
    double sil = computeSilhouetteScore(points, hash->labels, 9);
    double sse = computeClusteringSSE(points, hash->labels, 9);
    assert(fabs(ari - 1.0) < 1e-9);
    assert(sil > 0.9);
    assert(sse > 0.0);

    freeLinearDbscan(lin);
    freeHashDbscan(hash);
}

int main(void) {
    testHashTableExample();
    testPart1Examples();
    testPart2ClusteringExample();
    puts("Открытые тесты lab7 пройдены");
    return 0;
}
