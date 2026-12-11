#include "lab4.h"
#include "knn_config.h"
#include <stdio.h>
#include <stdlib.h>

// Готовая программа: обучает kNN на data/train.csv, предсказывает качество
// вин из data/test.csv, пишет предсказания в predictions.csv и печатает RMSE.
// Пути можно передать аргументами: ./knn train.csv test.csv predictions.csv [k]

static void freeDataset(Dataset *dataset) {
#if ISU_ID % 2 == 0
    freeVector(dataset);
#else
    freeList(dataset);
#endif
}

int main(int argc, char **argv) {
    const char *trainPath = argc > 1 ? argv[1] : "data/train.csv";
    const char *testPath = argc > 2 ? argv[2] : "data/test.csv";
    const char *outputPath = argc > 3 ? argv[3] : "predictions.csv";
    int k = argc > 4 ? atoi(argv[4]) : KNN_K;

    Dataset *train = readDataset(trainPath);
    Dataset *test = readDataset(testPath);
    if (train == NULL || test == NULL) {
        fprintf(stderr, "Не удалось прочитать %s или %s\n", trainPath, testPath);
        freeDataset(train);
        freeDataset(test);
        return 1;
    }
    printf("train: %d вин, test: %d вин, k = %d\n", train->size, test->size, k);

    struct KnnModel *model = fitKnn(train, k);
    double *predictions = predictDataset(model, test);
    if (model == NULL || predictions == NULL) {
        fprintf(stderr, "Не удалось обучить модель или сделать предсказания\n");
        freeKnn(model);
        freeDataset(train);
        freeDataset(test);
        return 1;
    }

    if (writePredictions(outputPath, predictions, test->size) != 0) {
        fprintf(stderr, "Не удалось записать %s\n", outputPath);
    } else {
        printf("Предсказания записаны в %s\n", outputPath);
    }
    printf("RMSE на test: %.4f\n", computeRmse(predictions, test));

    free(predictions);
    freeKnn(model);
    freeDataset(train);
    freeDataset(test);
    return 0;
}
