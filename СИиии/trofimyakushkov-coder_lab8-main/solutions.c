#include "lab8.h"
#include <stdint.h>
#include <stdlib.h>

// Пишите только функции своего варианта по чётности ISU_ID в variant.h.
// main() писать не нужно: он находится в tests.c и benchmark.c.

#if ISU_ID % 2 == 0

// Шаг 1 (чётный вариант): пузырьковая сортировка по неубыванию, O(N^2).
void bubbleSort(int *arr, size_t n) {
    // TODO: реализовать bubbleSort
    (void)arr;
    (void)n;
}

// Шаг 2 (чётный вариант): быстрая сортировка участка arr[low..high], O(N log N).
void quickSort(int *arr, int low, int high) {
    // TODO: реализовать quickSort
    // Не забудьте базовый случай (arr == NULL || low < 0 || low >= high)
    // и выбор хорошего опорного элемента (середина или медиана трёх).
    (void)arr;
    (void)low;
    (void)high;
}

// Шаг 3 (чётный вариант): сортировка подсчётом для чисел из [0, maxValue], O(N + maxValue).
void countingSort(int *arr, size_t n, int maxValue) {
    // TODO: реализовать countingSort
    // Выделите счётчик размера (size_t)maxValue + 1 (calloc) и освободите его (free).
    (void)arr;
    (void)n;
    (void)maxValue;
}

#else

// Шаг 1 (нечётный вариант): сортировка вставками по неубыванию, O(N^2).
void insertionSort(int *arr, size_t n) {
    // TODO: реализовать insertionSort
    (void)arr;
    (void)n;
}

// Шаг 2 (нечётный вариант): сортировка слиянием участка arr[low..high], O(N log N).
void mergeSort(int *arr, int low, int high) {
    // TODO: реализовать mergeSort
    // Не забудьте базовый случай (arr == NULL || low < 0 || low >= high)
    // и освобождение временного буфера слияния.
    (void)arr;
    (void)low;
    (void)high;
}

// Шаг 3 (нечётный вариант): поразрядная сортировка (LSD Radix Sort) для произвольных int, O(N).
void radixSort(int *arr, size_t n) {
    // TODO: реализовать radixSort (например, 4 прохода по 8 бит по основанию 256).
    // Подсказка для отрицательных чисел: при преобразовании в uint32_t инвертируйте
    // знаковый бит: (uint32_t)arr[i] ^ 0x80000000U — тогда порядок uint32_t совпадёт с int32_t.
    (void)arr;
    (void)n;
}

#endif
