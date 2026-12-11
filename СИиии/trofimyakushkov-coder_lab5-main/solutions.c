#include "lab5.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>

// Здесь пишите функции своего варианта из lab5.h и свои вспомогательные функции.
// Начните с коллекции: перенесите свой Vector или List из lab4 и замените
// struct Wine на void * — коллекция больше не знает, что в ней лежит.
// Чётный ISU ID: createVector, appendVectorItem, getVectorItem, removeVectorItem, freeVector.
// Нечётный ISU ID: createList, appendListItem, getListItem, removeListItem, freeList.
// Всем: predictKnn, splitCollection, computeMetrics, computeMeanStd и по пять
// функций на каждый датасет (load*, prepare*, *Distance, *Class, free*).
// Структуры объектов датасетов (struct Pokemon и т.д.) объявляйте здесь же.
// main() писать не нужно: он находится в benchmark.c и tests.c.


Collection *createList(void) {
    Collection *list = malloc(sizeof(Collection));
    if (list == NULL) {
        return NULL;
    }
    list->head = NULL;
    list->tail = NULL;
    list->size = 0;
    return list;
}

int appendListItem(Collection *list, void *item) {
    if (list == NULL || item == NULL) {
        return -1;
    }
    struct ListNode *node = malloc(sizeof(struct ListNode));
    if (node == NULL) {
        return -1;
    }
    node->item = item;
    node->next = NULL;
    if (list->head == NULL) {
        list->head = node;
        list->tail = node;
    } else {
        list->tail->next = node;
        list->tail = node;
    }
    list->size++;
    return 0;
}

void *getListItem(const struct List *list, size_t index) {
    if (list == NULL || index >= list->size) {
        return NULL;
    }
    struct ListNode *current = list->head;
    for (size_t i = 0; i < index; i++) {
        current = current->next;
    }
    return current->item;
}

void *removeListItem(Collection *list, size_t index) {
    if (list == NULL || index >= list->size) {
        return NULL;
    }
    struct ListNode *current;
    struct ListNode *previous = NULL;
    current = list->head;
    for (size_t i = 0; i < index; i++) {
        previous = current;
        current = current->next;
    }
    void *item = current->item;
    if (previous == NULL) {
        list->head = current->next;
    } else {
        previous->next = current->next;
    }
    if (current == list->tail) {
        list->tail = previous;
    }
    free(current);
    list->size--;
    if (list->size == 0) {
        list->head = NULL;
        list->tail = NULL;
    }
    return item;
}

void freeList(Collection *list, FreeFn freeItem) {
    if (list == NULL) {
        return;
    }
    struct ListNode *current = list->head;
    while (current != NULL) {
        struct ListNode *next = current->next;
        if (freeItem != NULL) {
            freeItem(current->item);
        }
        free(current);
        current = next;
    }
    free(list);
}

// Один найденный сосед
struct Neighbor {
    double distance;
    int classId;
};

int predictKnn(const Collection *train, const void *query, size_t k,
               DistanceFn distance, ClassFn getClass) {
    if (train == NULL || query == NULL || distance == NULL ||
        getClass == NULL || k == 0 || train->size == 0) {
        return -1;
    }
    if (k > train->size) {
        k = train->size;
    }
    struct Neighbor *neighbors = malloc(k * sizeof(struct Neighbor));
    if (neighbors == NULL) {
        return -1;
    }
    size_t count = 0;
    const struct ListNode *node = train->head;
    while (node != NULL) {
        double currentDistance = distance(query, node->item);
        int currentClass = getClass(node->item);
        if (!isfinite(currentDistance) || currentDistance < 0 || currentClass < 0) {
            free(neighbors);
            return -1;
        }
        if (count < k || currentDistance < neighbors[count - 1].distance) {
            size_t position;
            if (count < k) {
                position = count;
                count++;
            } else {
                position = k - 1;
            }
            while (position > 0 &&
                   neighbors[position - 1].distance > currentDistance) {
                neighbors[position] = neighbors[position - 1];
                position--;
            }
            neighbors[position].distance = currentDistance;
            neighbors[position].classId = currentClass;
        }
        node = node->next;
    }
    int bestClass = -1;
    size_t bestVotes = 0;
    double bestDistance = INFINITY;
    for (size_t i = 0; i < count; i++) {
        size_t votes = 0;
        for (size_t j = 0; j < count; j++) {
            if (neighbors[i].classId == neighbors[j].classId) {
                votes++;
            }
        }
        if (votes > bestVotes || (votes == bestVotes && neighbors[i].distance < bestDistance)) {
            bestVotes = votes;
            bestClass = neighbors[i].classId;
            bestDistance = neighbors[i].distance;
        }
    }
    free(neighbors);
    return bestClass;
}

struct ItemClass {
    void *item;
    int classId;
};

static int compareItemsByClass(const void *a, const void *b) {
    const struct ItemClass *first = a;
    const struct ItemClass *second = b;
    if (first->classId < second->classId) {
        return -1;
    }
    if (first->classId > second->classId) {
        return 1;
    }
    return 0;
}

static unsigned long long nextRandom(unsigned long long *state) {
    unsigned long long value = (*state += 0x9E3779B97F4A7C15ULL);
    value = (value ^ (value >> 30)) * 0xBF58476D1CE4E5B9ULL;
    value = (value ^ (value >> 27)) * 0x94D049BB133111EBULL;
    return value ^ (value >> 31);
}

int splitCollection(const Collection *data, double trainShare,
                    unsigned long long seed, ClassFn getClass,
                    Collection **train, Collection **test) {
    if (data == NULL || train == NULL || test == NULL ||
        train == test || getClass == NULL ||
        !isfinite(trainShare) ||
        trainShare <= 0.0 || trainShare >= 1.0) {
        return -1;
    }
    struct ItemClass *items = NULL;
    if (data->size > 0) {
        items = malloc(data->size * sizeof(struct ItemClass));
        if (items == NULL) {
            return -1;
        }
    }
    size_t index = 0;
    const struct ListNode *node = data->head;
    while (node != NULL) {
        int classId = getClass(node->item);
        if (classId < 0 || index >= data->size) {
            free(items);
            return -1;
        }
        items[index].item = node->item;
        items[index].classId = classId;
        index++;
        node = node->next;
    }
    if (index != data->size) {
        free(items);
        return -1;
    }
    if (data->size > 0) {
        qsort(items, data->size, sizeof(struct ItemClass),
              compareItemsByClass);
    }
    Collection *trainList = createList();
    Collection *testList = createList();
    if (trainList == NULL || testList == NULL) {
        freeList(trainList, NULL);
        freeList(testList, NULL);
        free(items);
        return -1;
    }
    unsigned long long randomState = seed;
    size_t start = 0;
    while (start < data->size) {
        size_t end = start + 1;
        while (end < data->size &&
               items[end].classId == items[start].classId) {
            end++;
        }
        size_t classSize = end - start;
        for (size_t i = classSize; i > 1; i--) {
            size_t j = nextRandom(&randomState) % i;
            struct ItemClass temp = items[start + i - 1];
            items[start + i - 1] = items[start + j];
            items[start + j] = temp;
        }
        size_t trainCount =
            (size_t)floor(classSize * trainShare + 0.5);
        for (size_t i = 0; i < classSize; i++) {
            int result;
            if (i < trainCount) {
                result = appendListItem(trainList, items[start + i].item);
            } else {
                result = appendListItem(testList, items[start + i].item);
            }
            if (result != 0) {
                freeList(trainList, NULL);
                freeList(testList, NULL);
                free(items);
                return -1;
            }
        }
        start = end;
    }
    free(items);
    *train = trainList;
    *test = testList;
    return 0;
}

struct Metrics computeMetrics(const int *actual, const int *predicted, size_t count) {
    struct Metrics result = {NAN, NAN, NAN, NAN};
    if (actual == NULL || predicted == NULL || count == 0) {
        return result;
    }
    size_t tp = 0;
    size_t fp = 0;
    size_t fn = 0;
    size_t tn = 0;
    for (size_t i = 0; i < count; i++) {
        int realPositive = (actual[i] == 1);
        int predictedPositive = (predicted[i] == 1);
        if (realPositive && predictedPositive) {
            tp++;
        } else if (!realPositive && predictedPositive) {
            fp++;
        } else if (realPositive && !predictedPositive) {
            fn++;
        } else {
            tn++;
        }
    }
    result.accuracy = (double)(tp + tn) / count;
    if (tp + fp > 0) {
        result.precision = (double)tp / (tp + fp);
    } else {
        result.precision = 0.0;
    }
    if (tp + fn > 0) {
        result.recall = (double)tp / (tp + fn);
    } else {
        result.recall = 0.0;
    }
    if (result.precision + result.recall > 0) {
        result.f1 = 2.0 * result.precision * result.recall / (result.precision + result.recall);
    } else {
        result.f1 = 0.0;
    }
    return result;
}

int computeMeanStd(const double *values, size_t count,
                   double *mean, double *std) {
    if (values == NULL || count == 0 || mean == NULL || std == NULL) {
        return -1;
    }
    double sum = 0.0;
    for (size_t i = 0; i < count; i++) {
        if (!isfinite(values[i])) {
            return -1;
        }
        sum += values[i];
    }
    *mean = sum / count;
    if (count == 1) {
        *std = 0.0;
        return 0;
    }
    double squaredDifferences = 0.0;
    for (size_t i = 0; i < count; i++) {
        double difference = values[i] - *mean;
        squaredDifferences += difference * difference;
    }
    *std = sqrt(squaredDifferences / (count - 1));
    return 0;
}

#define POKEMON_FEATURES 8
#define POKEMON_COLUMNS 32

struct Pokemon {
    double features[POKEMON_FEATURES];
    int legendary;
};

static size_t splitCsv(char *line, char **fields, size_t maxFields) {
    size_t count = 0;
    fields[count++] = line;
    for (char *p = line; *p != '\0'; p++) {
        if (*p == ',') {
            *p = '\0';
            if (count >= maxFields) {
                return 0;
            }
            fields[count++] = p + 1;
        }
    }
    return count;
}

static int findColumn(char **header, size_t count, const char *name) {
    for (size_t i = 0; i < count; i++) {
        if (strcmp(header[i], name) == 0) {
            return (int)i;
        }
    }
    return -1;
}

static int parseNumber(const char *text, double *value) {
    if (text == NULL || *text == '\0') {
        return -1;
    }
    char *end;
    double number = strtod(text, &end);
    if (*end != '\0' || !isfinite(number)) {
        return -1;
    }
    *value = number;
    return 0;
}

Collection *loadPokemon(const char *path) {
    if (path == NULL) {
        return NULL;
    }
    FILE *file = fopen(path, "r");
    if (file == NULL) {
        return NULL;
    }
    char line[4096];
    char *header[POKEMON_COLUMNS];
    if (fgets(line, sizeof(line), file) == NULL) {
        fclose(file);
        return NULL;
    }
    line[strcspn(line, "\r\n")] = '\0';
    size_t headerCount = splitCsv(line, header, POKEMON_COLUMNS);
    if (headerCount == 0) {
        fclose(file);
        return NULL;
    }
    const char *names[POKEMON_FEATURES] = {
        "Total", "HP", "Attack", "Defense",
        "Sp. Atk", "Sp. Def", "Speed", "Generation"
    };
    int columns[POKEMON_FEATURES];
    for (size_t i = 0; i < POKEMON_FEATURES; i++) {
        columns[i] = findColumn(header, headerCount, names[i]);
        if (columns[i] < 0) {
            fclose(file);
            return NULL;
        }
    }
    int legendaryColumn = findColumn(header, headerCount, "Legendary");
    if (legendaryColumn < 0) {
        fclose(file);
        return NULL;
    }
    Collection *data = createList();
    if (data == NULL) {
        fclose(file);
        return NULL;
    }
    while (fgets(line, sizeof(line), file) != NULL) {
        line[strcspn(line, "\r\n")] = '\0';
        if (line[0] == '\0') {
            continue;
        }
        char *fields[POKEMON_COLUMNS];
        size_t fieldCount = splitCsv(line, fields, POKEMON_COLUMNS);
        if (fieldCount == 0) {
            continue;
        }
        if ((size_t)legendaryColumn >= fieldCount) {
            continue;
        }
        struct Pokemon *pokemon = malloc(sizeof(struct Pokemon));
        if (pokemon == NULL) {
            freeList(data, freePokemon);
            fclose(file);
            return NULL;
        }
        int valid = 1;
        for (size_t i = 0; i < POKEMON_FEATURES; i++) {
            if ((size_t)columns[i] >= fieldCount ||
                parseNumber(fields[columns[i]], &pokemon->features[i]) != 0) {
                valid = 0;
                break;
            }
        }
        const char *label = fields[legendaryColumn];
        if (valid && strcmp(label, "True") == 0) {
            pokemon->legendary = 1;
        } else if (valid && strcmp(label, "False") == 0) {
            pokemon->legendary = 0;
        } else {
            valid = 0;
        }
        if (!valid) {
            free(pokemon);
            continue;
        }
        if (appendListItem(data, pokemon) != 0) {
            free(pokemon);
            freeList(data, freePokemon);
            fclose(file);
            return NULL;
        }
    }
    fclose(file);
    return data;
}

int preparePokemon(const Collection *train, const Collection *test) {
    if (train == NULL || test == NULL) {
        return -1;
    }
    return 0;
}

double pokemonDistance(const void *a, const void *b) {
    if (a == NULL || b == NULL) {
        return NAN;
    }
    const struct Pokemon *left = a;
    const struct Pokemon *right = b;
    double distance = 0.0;
    for (size_t i = 0; i < POKEMON_FEATURES; i++) {
        double difference = left->features[i] - right->features[i];
        distance += difference * difference;
    }
    return distance;
}

int pokemonClass(const void *item) {
    if (item == NULL) {
        return -1;
    }
    const struct Pokemon *pokemon = item;
    return pokemon->legendary;
}
void freePokemon(void *item) {
    free(item);
}

#define SPEED_DATING_FEATURES 58
#define SPEED_DATING_COLUMNS 130

struct SpeedDating {
    double features[SPEED_DATING_FEATURES];
    int match;
};

static size_t splitSpeedDatingCsv(
    char *line,
    char **fields,
    size_t maxFields
) {
    size_t count = 0;
    char *read = line;
    char *write = line;
    while (1) {
        if (count >= maxFields) return 0;
        fields[count++] = write;
        char quote = '\0';
        if (*read == '"' || *read == '\'') {
            quote = *read;
            read++;
        }
        while (*read != '\0' && *read != '\r' && *read != '\n') {
            if (quote != '\0' && *read == quote) {
                if (read[1] == quote) {
                    *write++ = quote;
                    read += 2;
                } else {
                    read++;
                    quote = '\0';
                    if (*read == ',') break;
                }
            } else if (quote == '\0' && *read == ',') {
                break;
            } else {
                *write++ = *read++;
            }
        }
        int hasComma = (*read == ',');
        if (hasComma) read++;
        *write++ = '\0';
        if (!hasComma) break;
    }
    return count;
}

Collection *loadSpeedDating(const char *path) {
    if (path == NULL) return NULL;
    FILE *file = fopen(path, "r");
    if (file == NULL) return NULL;
    char line[8192];
    char *header[SPEED_DATING_COLUMNS];
    if (fgets(line, sizeof(line), file) == NULL) {
        fclose(file);
        return NULL;
    }
    size_t headerCount = splitSpeedDatingCsv(
        line, header, SPEED_DATING_COLUMNS
    );
    if (headerCount == 0) {
        fclose(file);
        return NULL;
    }
    const char *featureNames[SPEED_DATING_FEATURES] = {
        "age", "age_o", "samerace",
        "importance_same_race", "importance_same_religion",
        "pref_o_attractive", "pref_o_sincere",
        "pref_o_intelligence", "pref_o_funny",
        "pref_o_ambitious", "pref_o_shared_interests",
        "attractive_o", "sinsere_o", "intelligence_o",
        "funny_o", "ambitous_o", "shared_interests_o",
        "attractive_important", "sincere_important",
        "intellicence_important", "funny_important",
        "ambtition_important", "shared_interests_important",
        "attractive", "sincere", "intelligence",
        "funny", "ambition",
        "attractive_partner", "sincere_partner",
        "intelligence_partner", "funny_partner",
        "ambition_partner", "shared_interests_partner",
        "sports", "tvsports", "exercise", "dining",
        "museums", "art", "hiking", "gaming",
        "clubbing", "reading", "tv", "theater",
        "movies", "concerts", "music", "shopping",
        "yoga", "interests_correlate",
        "expected_happy_with_sd_people",
        "expected_num_interested_in_me",
        "expected_num_matches", "like",
        "guess_prob_liked", "met"
    };
    int featureColumns[SPEED_DATING_FEATURES];
    for (size_t i = 0; i < SPEED_DATING_FEATURES; i++) {
        featureColumns[i] = findColumn(
            header, headerCount, featureNames[i]
        );
        if (featureColumns[i] < 0) {
            fclose(file);
            return NULL;
        }
    }
    int matchColumn = findColumn(header, headerCount, "match");
    if (matchColumn < 0) {
        fclose(file);
        return NULL;
    }
    Collection *data = createList();
    if (data == NULL) {
        fclose(file);
        return NULL;
    }
    char *fields[SPEED_DATING_COLUMNS];
    while (fgets(line, sizeof(line), file) != NULL) {
        line[strcspn(line, "\r\n")] = '\0';
        if (line[0] == '\0') continue;
        size_t fieldCount = splitSpeedDatingCsv(
            line, fields, SPEED_DATING_COLUMNS
        );
        if (fieldCount != headerCount) continue;
        struct SpeedDating *item = malloc(sizeof(struct SpeedDating));
        if (item == NULL) {
            freeList(data, freeSpeedDating);
            fclose(file);
            return NULL;
        }
        int valid = 1;
        for (size_t i = 0; i < SPEED_DATING_FEATURES; i++) {
            if (parseNumber(
                fields[featureColumns[i]],
                &item->features[i]
            ) != 0) {
                valid = 0;
                break;
            }
        }
        double target;
        if (valid &&
            parseNumber(fields[matchColumn], &target) == 0 &&
            (target == 0.0 || target == 1.0)) {
            item->match = (int)target;
        } else {
            valid = 0;
        }
        if (!valid) {
            free(item);
            continue;
        }
        if (appendListItem(data, item) != 0) {
            free(item);
            freeList(data, freeSpeedDating);
            fclose(file);
            return NULL;
        }
    }
    fclose(file);
    return data;
}

int prepareSpeedDating(
    const Collection *train,
    const Collection *test
) {
    if (train == NULL || test == NULL) return -1;
    return 0;
}

double speedDatingDistance(const void *a, const void *b) {
    if (a == NULL || b == NULL) return NAN;
    const struct SpeedDating *left = a;
    const struct SpeedDating *right = b;
    double distance = 0.0;
    for (size_t i = 0; i < SPEED_DATING_FEATURES; i++) {
        double difference =
            left->features[i] - right->features[i];
        distance += difference * difference;
    }
    return distance;
}

int speedDatingClass(const void *item) {
    if (item == NULL) return -1;
    const struct SpeedDating *person = item;
    return person->match;
}
void freeSpeedDating(void *item) {
    free(item);
}

#define STUDENT_FEATURES 13
#define STUDENT_COLUMNS 40

struct Student {
    double features[STUDENT_FEATURES];
    int passed;
};

static size_t splitStudentCsv(
    char *line,
    char **fields,
    size_t maxFields
) {
    size_t count = 0;
    char *read = line;
    char *write = line;
    while (1) {
        if (count >= maxFields) return 0;
        fields[count++] = write;
        char quote = '\0';
        if (*read == '"' || *read == '\'') {
            quote = *read;
            read++;
        }
        while (*read != '\0' && *read != '\r' && *read != '\n') {
            if (quote != '\0' && *read == quote) {
                if (read[1] == quote) {
                    *write++ = quote;
                    read += 2;
                } else {
                    read++;
                    quote = '\0';
                    if (*read == ';') break;
                }
            } else if (quote == '\0' && *read == ';') {
                break;
            } else {
                *write++ = *read++;
            }
        }
        int hasDelimiter = (*read == ';');
        if (hasDelimiter) read++;
        *write++ = '\0';
        if (!hasDelimiter) break;
    }
    return count;
}

Collection *loadStudents(const char *path) {
    if (path == NULL) return NULL;
    FILE *file = fopen(path, "r");
    if (file == NULL) return NULL;
    char line[4096];
    char *header[STUDENT_COLUMNS];
    if (fgets(line, sizeof(line), file) == NULL) {
        fclose(file);
        return NULL;
    }
    size_t headerCount =
        splitStudentCsv(line, header, STUDENT_COLUMNS);
    if (headerCount == 0) {
        fclose(file);
        return NULL;
    }
    const char *featureNames[STUDENT_FEATURES] = {
        "age", "Medu", "Fedu", "traveltime",
        "studytime", "failures", "famrel",
        "freetime", "goout", "Dalc", "Walc",
        "health", "absences"
    };
    int featureColumns[STUDENT_FEATURES];
    for (size_t i = 0; i < STUDENT_FEATURES; i++) {
        featureColumns[i] =
            findColumn(header, headerCount, featureNames[i]);
        if (featureColumns[i] < 0) {
            fclose(file);
            return NULL;
        }
    }
    int gradeColumn = findColumn(header, headerCount, "G3");
    if (gradeColumn < 0) {
        fclose(file);
        return NULL;
    }
    Collection *data = createList();
    if (data == NULL) {
        fclose(file);
        return NULL;
    }
    char *fields[STUDENT_COLUMNS];
    while (fgets(line, sizeof(line), file) != NULL) {
        line[strcspn(line, "\r\n")] = '\0';
        if (line[0] == '\0') continue;
        size_t fieldCount =
            splitStudentCsv(line, fields, STUDENT_COLUMNS);
        if (fieldCount != headerCount) continue;
        struct Student *item = malloc(sizeof(struct Student));
        if (item == NULL) {
            freeList(data, freeStudent);
            fclose(file);
            return NULL;
        }
        int valid = 1;
        for (size_t i = 0; i < STUDENT_FEATURES; i++) {
            if (parseNumber(
                    fields[featureColumns[i]],
                    &item->features[i]) != 0) {
                valid = 0;
                break;
            }
        }
        double grade;
        if (valid &&
            parseNumber(fields[gradeColumn], &grade) == 0) {
            item->passed = (grade >= 10.0) ? 1 : 0;
        } else {
            valid = 0;
        }
        if (!valid) {
            free(item);
            continue;
        }
        if (appendListItem(data, item) != 0) {
            free(item);
            freeList(data, freeStudent);
            fclose(file);
            return NULL;
        }
    }
    fclose(file);
    return data;
}

int prepareStudents(
    const Collection *train,
    const Collection *test
) {
    if (train == NULL || test == NULL) return -1;
    return 0;
}

double studentDistance(const void *a, const void *b) {
    if (a == NULL || b == NULL) return NAN;
    const struct Student *left = a;
    const struct Student *right = b;
    double distance = 0.0;
    for (size_t i = 0; i < STUDENT_FEATURES; i++) {
        double difference =
            left->features[i] - right->features[i];
        distance += difference * difference;
    }
    return distance;
}

int studentClass(const void *item) {
    if (item == NULL) return -1;
    const struct Student *student = item;
    return student->passed;
}

void freeStudent(void *item) {
    free(item);
}