#include "lab4.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

// Это только примеры. Закрытые тесты проверяют гораздо больше — дописывайте свои.

// Создание и удаление коллекции своего варианта — чтобы примеры ниже
// были одинаковыми для Vector и List.
#if ISU_ID % 2 == 0
static Dataset *newDataset(void) {
    return createVector(0);
}

static int append(Dataset *dataset, const struct Wine *wine) {
    return appendVectorItem(dataset, wine);
}

static void destroy(Dataset *dataset) {
    freeVector(dataset);
}
#else
static Dataset *newDataset(void) {
    return createList();
}

static int append(Dataset *dataset, const struct Wine *wine) {
    return appendListItem(dataset, wine);
}

static void destroy(Dataset *dataset) {
    freeList(dataset);
}
#endif

static struct Wine makeWine(double value, double quality) {
    struct Wine wine;
    for (int i = 0; i < FEATURE_COUNT; i++) {
        wine.features[i] = value;
    }
    wine.quality = quality;
    return wine;
}

#if ISU_ID % 2 == 0

void testVectorExample(void) {
    struct Vector *vector = createVector(0);
    assert(vector != NULL);
    assert(vector->size == 0);

    struct Wine wine = makeWine(1, 6);
    assert(appendVectorItem(vector, &wine) == 0);
    wine.quality = 7;  // в векторе лежит копия, её это не меняет
    assert(appendVectorItem(vector, &wine) == 0);
    assert(vector->size == 2);
    assert(vector->data[0].quality == 6);
    assert(vector->data[1].quality == 7);
    assert(appendVectorItem(NULL, &wine) == -1);

    freeVector(vector);
}

#else

void testListExample(void) {
    struct List *list = createList();
    assert(list != NULL);
    assert(list->head == NULL);
    assert(list->size == 0);

    struct Wine wine = makeWine(1, 6);
    assert(appendListItem(list, &wine) == 0);
    wine.quality = 7;  // в узле лежит копия, её это не меняет
    assert(appendListItem(list, &wine) == 0);
    assert(list->size == 2);
    assert(list->head->data.quality == 6);
    assert(list->head->next->data.quality == 7);
    assert(appendListItem(NULL, &wine) == -1);

    freeList(list);
}

#endif

void testReadExample(void) {
    const char *path = "tests_example.csv";
    FILE *file = fopen(path, "w");
    assert(file != NULL);
    fprintf(file, "fixed_acidity,volatile_acidity,citric_acid,residual_sugar,chlorides,"
                  "free_sulfur_dioxide,total_sulfur_dioxide,density,ph,sulphates,alcohol,quality\n");
    fprintf(file, "7,0.27,0.36,20.7,0.045,45,170,1.001,3,0.45,8.8,6\n");
    fprintf(file, "6.3,,0.34,1.6,0.049,14,132,0.994,3.3,0.49,9.5,\n");
    fclose(file);

    Dataset *dataset = readDataset(path);
    remove(path);
    assert(dataset != NULL);
    assert(dataset->size == 2);  // строка с пустыми ячейками тоже читается
    destroy(dataset);

    assert(readDataset("нет_такого_файла.csv") == NULL);
}

void testKnnExample(void) {
    // Два «плохих» вина рядом друг с другом и два «хороших» далеко
    Dataset *train = newDataset();
    struct Wine bad1 = makeWine(1.0, 4);
    struct Wine bad2 = makeWine(1.2, 5);
    struct Wine good = makeWine(9.0, 8);
    struct Wine broken = makeWine(9.2, 7);
    broken.features[2] = NAN;  // неполная строка: в базовой версии её пропускаем
    append(train, &bad1);
    append(train, &bad2);
    append(train, &good);
    append(train, &broken);

    struct KnnModel *model = fitKnn(train, 2);
    assert(model != NULL);
    destroy(train);  // у модели своя копия данных

    struct Wine query = makeWine(1.1, NAN);
    double predicted = predictKnn(model, &query);
    printf("Предсказание для вина рядом с плохими: %.2f\n", predicted);
    assert(fabs(predicted - 4.5) < 1e-9);  // среднее двух ближайших: (4 + 5) / 2

    assert(fitKnn(NULL, 2) == NULL);
    assert(isnan(predictKnn(NULL, &query)));
    freeKnn(model);
}

void testRmseExample(void) {
    Dataset *test = newDataset();
    struct Wine first = makeWine(0, 5);
    struct Wine second = makeWine(0, 7);
    append(test, &first);
    append(test, &second);

    double predictions[] = {6, 6};
    // sqrt(((6 - 5)^2 + (6 - 7)^2) / 2) = 1
    assert(fabs(computeRmse(predictions, test) - 1) < 1e-9);
    assert(writePredictions("tests_predictions.csv", predictions, 2) == 0);
    remove("tests_predictions.csv");
    destroy(test);
}

int main(void) {
#if ISU_ID % 2 == 0
    testVectorExample();
#else
    testListExample();
#endif
    testReadExample();
    testKnnExample();
    testRmseExample();
    puts("Открытые тесты lab4 пройдены");
    return 0;
}
