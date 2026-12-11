#include "lab4.h"
#include "knn_config.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Начните с того, что перенесёте сюда свой Vector или List из lab3 и замените int на struct Wine.
// Нечётный ISU ID: createList, appendListItem, freeList.
// Всем: readDataset, writePredictions, fitKnn, predictKnn, predictDataset, computeRmse, freeKnn.

struct List *createList(void){
    struct List *list = malloc(sizeof(struct List));
    if (list == NULL){
        return NULL;
    }
    list->head = NULL;
    list->size = 0;
    return list;
}

int appendListItem(struct List *list, const struct Wine *wine){
    if (list == NULL || wine == NULL){
        return -1;
    }
    struct ListNode *newNode = malloc(sizeof(struct ListNode));
    if (newNode == NULL){
        return -1;
    }
    newNode->data = *wine;
    newNode->next = NULL;
    if (list->head == NULL){
        list->head = newNode;
    } else{
        struct ListNode *current = list->head;
        while (current->next != NULL){
            current = current->next;
        }
        current->next = newNode;
    }
    list->size++;
    return 0;
}

void freeList(struct List *list){
    if (list == NULL){
        return;
    }
    struct ListNode *current = list->head;
    while (current != NULL){
        struct ListNode *next = current->next;
        free(current);
        current = next;
    }
    free(list);
}

Dataset *readDataset(const char *path){
    if (path == NULL){
        return NULL;
    }
    FILE *file = fopen(path, "r");
    if (file == NULL){
        return NULL;
    }
    Dataset *dataset = createList();
    if (dataset == NULL){
        fclose(file);
        return NULL;
    }
    char line[256];
    if (fgets(line, sizeof(line), file) == NULL){
        fclose(file);
        return dataset;
    }
    while (fgets(line, sizeof(line), file) != NULL){
        if (line[0] == '\n' || line[0] == '\r' || line[0] == '\0'){
            continue;
        }
        struct Wine wine;
        for (int i = 0; i < FEATURE_COUNT; i++){
            wine.features[i] = NAN;
        }
        wine.quality = NAN;
        char *field = line;
        line[strcspn(line, "\r\n")] = '\0';
        for (int i = 0; i < FEATURE_COUNT + 1; i++){
            char *comma = strchr(field, ',');
            if (comma != NULL){
                *comma = '\0';
            }
            double value = NAN;
            if (*field != '\0'){
                char *end;
                double parsed = strtod(field, &end);
                if (end != field && *end == '\0'){
                    value = parsed;
                }
            }
            if (i < FEATURE_COUNT){
                wine.features[i] = value;
            } else{
                wine.quality = value;
            }
            if (comma == NULL){
                break;
            }
            field = comma + 1;
        }
        if (appendListItem(dataset, &wine) != 0){
            freeList(dataset);
            fclose(file);
            return NULL;
        }
    }
    fclose(file);
    return dataset;
}

struct KnnModel *fitKnn(const Dataset *train, int k){
    if (train == NULL || k <= 0){
        return NULL;
    }
    struct KnnModel *model = malloc(sizeof(struct KnnModel));
    if (model == NULL){
        return NULL;
    }
    model->k = k;
    model->train = createList();
    if (model->train == NULL){
        free(model);
        return NULL;
    }
    double sums[FEATURE_COUNT] = {0};
    int counts[FEATURE_COUNT] = {0};
    struct ListNode *current = train->head;
    while (current != NULL){
        for (int i = 0; i < FEATURE_COUNT; i++){
            if (!isnan(current->data.features[i])){
                sums[i] += current->data.features[i];
                counts[i]++;
            }
        }
        current = current->next;
    }
    for (int i = 0; i < FEATURE_COUNT; i++){
        if (counts[i] > 0){
            model->fill[i] = sums[i] / counts[i];
        } else{
            model->fill[i] = 0.0;
        }
    }
    current = train->head;
    while (current != NULL){
        if (!isnan(current->data.quality)){
            struct Wine wine = current->data;
            for (int i = 0; i < FEATURE_COUNT; i++){
                if (isnan(wine.features[i])){
                    wine.features[i] = model->fill[i];
                }
            }
            if (appendListItem(model->train, &wine) != 0){
                freeKnn(model);
                return NULL;
            }
        }
        current = current->next;
    }
    if (model->train->size == 0){
        freeKnn(model);
        return NULL;
    }
    return model;
}

struct Neighbor {
    double distance;
    double quality;
};
double predictKnn(const struct KnnModel *model, const struct Wine *wine){
    if (model == NULL || wine == NULL || model->train == NULL || model->train->size <= 0 || model->k <= 0){
        return NAN;
    }
    struct Wine filledWine = *wine;
    for (int i = 0; i < FEATURE_COUNT; i++){
        if (isnan(filledWine.features[i])){
            filledWine.features[i] = model->fill[i];
        }
    }
    int count = model->k;
    if (count > model->train->size){
        count = model->train->size;
    }
    struct Neighbor *neighbors = malloc(count * sizeof(struct Neighbor));
    if (neighbors == NULL){
        return NAN;
    }
    struct ListNode *current = model->train->head;
    int neighborCount = 0;
    while (current != NULL){
        double distance = 0.0;
        for (int i = 0; i < FEATURE_COUNT; i++){
            double diff = filledWine.features[i] - current->data.features[i];
            distance += diff * diff;
        }
        int position;
        if (neighborCount < count){
            position = neighborCount;
            neighborCount++;
        } else if (distance < neighbors[count - 1].distance){
            position = count - 1;
        } else{
            current = current->next;
            continue;
        }
        while (position > 0 && neighbors[position - 1].distance > distance){
            neighbors[position] = neighbors[position - 1];
            position--;
        }
        neighbors[position].distance = distance;
        neighbors[position].quality = current->data.quality;
        current = current->next;
    }
    double sum = 0.0;
    for (int i = 0; i < neighborCount; i++){
        sum += neighbors[i].quality;
    }
    free(neighbors);
    return sum / neighborCount;
}

double *predictDataset(const struct KnnModel *model, const Dataset *test){
    if (model == NULL || test == NULL || test->size == 0){
        return NULL;
    }
    double *predictions = malloc(test->size * sizeof(double));
    if (predictions == NULL){
        return NULL;
    }
    struct ListNode *current = test->head;
    int i = 0;
    while (current != NULL){
        predictions[i] = predictKnn(model, &current->data);
        current = current->next;
        i++;
    }
    return predictions;
}

double computeRmse(const double *predictions, const Dataset *test){
    if (test == NULL || predictions == NULL){
        return NAN;
    }
    double sum = 0.0;
    int count = 0;
    struct ListNode *current = test->head;
    int i = 0;
    while (current != NULL){
        if (!isnan(current->data.quality)){
            double diff = predictions[i] - current->data.quality;
            sum += diff *diff;
            count++;
        }
        current = current->next;
        i++;
    }
    if (count == 0){
        return NAN;
    }
    return sqrt(sum / count);
}

int writePredictions(const char *path, const double *predictions, int count){
    if (path == NULL || predictions == NULL || count < 0){
        return -1;
    }
    FILE *file = fopen(path, "w");
    if (file == NULL){
        return -1;
    }
    int error = 0;
    if (fprintf(file, "quality\n") < 0){
        error = 1;
    }
    for (int i = 0; i < count && !error; i++){
        if (fprintf(file, "%.6f\n", predictions[i]) < 0){
            error = 1;
        }
    }
    if (fclose(file) != 0){
        error = 1;
    }
    if (error){
        return -1;
    } else{
        return 0;
    }
}

void freeKnn(struct KnnModel *model){
    if (model == NULL){
        return;
    }
    freeList(model->train);
    free(model);
}
