#ifndef LAB7_H
#define LAB7_H

#include "variant.h"
#include <stddef.h>

/* ========================= Указатели на функции ========================== */

// Хеш-функция ключа.
typedef size_t (*HashFn)(const void *key);

// Проверка равенства ключей: != 0 если ключи равны, 0 если не равны.
typedef int (*EqualsFn)(const void *a, const void *b);

// Освобождение ключа или значения (может быть NULL, если таблица не владеет).
typedef void (*FreeFn)(void *item);

// Callback для обхода всех элементов таблицы через htForEach.
typedef void (*HashIterFn)(const void *key, void *value, void *userData);

/* ======================= Вариант хеш-таблицы ============================= */

#if ISU_ID % 2 == 0
// Чётный ISU ID (кто делал Vector): разрешение коллизий на двусвязных списках.
struct HashNode {
    void *key;
    void *value;
    struct HashNode *prev;
    struct HashNode *next;
};

struct HashBucket {
    struct HashNode *head;
    struct HashNode *tail;
};

struct HashTable {
    struct HashBucket *buckets;
    size_t capacity;
    size_t size;
    HashFn hash;
    EqualsFn equals;
    FreeFn freeKey;
    FreeFn freeValue;
};
#else
// Нечётный ISU ID (кто делал List): открытая (свободная) адресация.
enum HashSlotState {
    HASH_SLOT_EMPTY = 0,
    HASH_SLOT_OCCUPIED = 1,
    HASH_SLOT_DELETED = 2
};

struct HashSlot {
    void *key;
    void *value;
    enum HashSlotState state;
};

struct HashTable {
    struct HashSlot *slots;
    size_t capacity;
    size_t size;
    size_t deletedCount;
    HashFn hash;
    EqualsFn equals;
    FreeFn freeKey;
    FreeFn freeValue;
};
#endif

/* ============================ API хеш-таблицы ============================ */

// Создаёт пустую хеш-таблицу. initialCapacity == 0 -> размер по умолчанию (16).
// При hash == NULL или equals == NULL (или нехватке памяти) возвращает NULL.
struct HashTable *htCreate(size_t initialCapacity, HashFn hash, EqualsFn equals,
                           FreeFn freeKey, FreeFn freeValue);

// Вставляет пару (key, value) или обновляет value, если key уже есть.
// При обновлении: если oldValue != value и freeValue != NULL, освобождает oldValue;
// прежний ключ сохраняется, а переданный key (если key != oldKey и freeKey != NULL)
// освобождается. Возвращает 0 при успехе, -1 при ошибке (table == NULL или key == NULL).
int htSet(struct HashTable *table, void *key, void *value);

// Возвращает value по ключу или NULL, если ключ не найден (или при ошибке).
void *htGet(const struct HashTable *table, const void *key);

// Проверяет наличие ключа: 1 если найден, 0 если нет (или при ошибке).
int htContains(const struct HashTable *table, const void *key);

// Удаляет ключ из таблицы. Ключ освобождается через freeKey (если задан),
// а value НЕ освобождается и возвращается вызывающему (или NULL, если не найден).
void *htRemove(struct HashTable *table, const void *key);

// Возвращает число элементов в таблице (0 если table == NULL).
size_t htSize(const struct HashTable *table);

// Вызывает fn(key, value, userData) для каждой записи в таблице.
void htForEach(const struct HashTable *table, HashIterFn fn, void *userData);

// Освобождает таблицу и все хранимые ключи/значения через freeKey/freeValue (если заданы).
void htFree(struct HashTable *table);

/* ====================== Часть 1. Задачи уровня Base ====================== */

// 1. Label Encoding: кодирует strings[0..count-1] числами 0, 1, 2... в порядке
// первого появления уникальной строки. Возвращает массив int длины count (malloc),
// а в *uniqueCount (если не NULL) записывает число уникальных категорий.
// При ошибке или count == 0 возвращает NULL (и *uniqueCount = 0, если uniqueCount != NULL).
int *labelEncode(const char *const *strings, size_t count, size_t *uniqueCount);

// 2. Частотный словарь (Word Count): подсчёт повторений и выбор топ-maxTop слов.
struct WordFreq {
    const char *word;  // указатель на строку из входного массива words
    size_t count;      // число вхождений
};

// Считает частоты слов в words[0..count-1] и записывает до maxTop самых частых
// слов в outTop по убыванию count (при равенстве count — по strcmp(a, b) < 0).
// Возвращает число записанных записей в outTop или -1 при ошибке.
int wordCountTop(const char *const *words, size_t count,
                 struct WordFreq *outTop, size_t maxTop);

// 3. Очистка датасета от дубликатов: возвращает новый массив указателей (malloc)
// только с первыми вхождениями строк из items[0..count-1] в исходном порядке.
// В *outCount записывает число уникальных элементов. При ошибке или count == 0 -> NULL.
const char **deduplicateStrings(const char *const *items, size_t count, size_t *outCount);

// 4. Data Leakage check: загружает trainIds[0..trainCount-1] в ХТ и считает,
// сколько элементов testIds[0..testCount-1] встречаются в trainIds.
// Возвращает количество совпадений или -1 при ошибке.
long countDataLeakage(const char *const *trainIds, size_t trainCount,
                      const char *const *testIds, size_t testCount);

// 5. Группировка и подсчёт среднего по категории (простейший Target Encoding).
struct CategoryMean {
    const char *category;  // указатель на строку из входного массива categories
    double mean;           // среднее значение для категории
    size_t count;          // число элементов этой категории
};

// Для параллельных массивов categories[0..count-1] и values[0..count-1] вычисляет
// среднее по каждой уникальной категории (в порядке первого появления категории).
// Возвращает массив struct CategoryMean (malloc), в *outCount — число категорий.
// При ошибке или count == 0 возвращает NULL (и *outCount = 0, если outCount != NULL).
struct CategoryMean *targetEncodeMean(const char *const *categories, const double *values,
                                      size_t count, size_t *outCount);

/* ============== Часть 2. Уровень Hard: кластеризация и метрики =========== */

struct Point2D {
    double x;
    double y;
};

// Линейная (точная) реализация DBSCAN на массиве точек (O(N^2) fit, O(N) predict).
struct LinearDbscan {
    struct Point2D *points;
    int *labels;          // метка кластера >= 0 или -1 (шум)
    size_t count;
    size_t numClusters;
    double eps;
    size_t minPts;
};

struct LinearDbscan *fitLinearDbscan(const struct Point2D *points, size_t count,
                                     double eps, size_t minPts);
int predictLinearDbscan(const struct LinearDbscan *model, struct Point2D query);
void freeLinearDbscan(struct LinearDbscan *model);

// Пространственное хеширование + агрегация ячеек (Grid-DBSCAN через HashTable).
struct GridCellKey {
    long long ix;
    long long iy;
};

struct GridCell {
    struct GridCellKey key;
    double sumX;
    double sumY;
    struct Point2D centroid;
    size_t count;
    int clusterId;        // >= 0 или -1 (шум)
};

struct HashDbscan {
    struct HashTable *cells;  // ключ: struct GridCellKey*, значение: struct GridCell*
    int *labels;              // метка кластера >= 0 или -1 (шум) для точек train
    size_t count;
    size_t numClusters;
    double gridStep;
    double mergeRadius;
    size_t minPts;
};

struct HashDbscan *fitHashDbscan(const struct Point2D *points, size_t count,
                                 double gridStep, double mergeRadius, size_t minPts);
int predictHashDbscan(const struct HashDbscan *model, struct Point2D query);
void freeHashDbscan(struct HashDbscan *model);

// Метрики качества кластеризации:
// Silhouette Score в [-1, 1] по точкам с labels[i] >= 0 (< 2 кластеров -> 0.0, ошибка -> NAN).
double computeSilhouetteScore(const struct Point2D *points, const int *labels, size_t count);

// Inertia / SSE: сумма квадратов расстояний от точек с labels[i] >= 0 до центроида их кластера.
// При ошибке (NULL или count == 0) -> NAN.
double computeClusteringSSE(const struct Point2D *points, const int *labels, size_t count);

// Adjusted Rand Index (ARI) в [-1, 1] между истинными и предсказанными метками (включая -1).
// При ошибке (NULL или count == 0) -> NAN.
double computeAdjustedRandIndex(const int *trueLabels, const int *predLabels, size_t count);

#endif
