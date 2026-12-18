#ifndef LAB8_H
#define LAB8_H

#include "variant.h"
#include <stddef.h>

/* ============================ Чётный ISU ID ============================== */

// 1. Пузырьковая сортировка по неубыванию, O(N^2).
// При arr == NULL или n <= 1 ничего не делает.
void bubbleSort(int *arr, size_t n);

// 2. Быстрая сортировка подмассива arr[low..high] включительно, O(N log N) в среднем.
// Важно: сортирует только диапазон [low..high] и не выходит за его пределы.
// При arr == NULL, low < 0 или low >= high ничего не делает.
// Выбирайте опорный элемент так, чтобы не деградировать в O(N^2) на отсортированных
// массивах (например, средний элемент или медиану трёх).
void quickSort(int *arr, int low, int high);

// 3. Сортировка подсчётом для неотрицательных целых чисел в диапазоне [0, maxValue], O(N + maxValue).
// При arr == NULL, n <= 1 или maxValue < 0 ничего не делает.
// Входной массив содержит элементы 0 <= arr[i] <= maxValue.
void countingSort(int *arr, size_t n, int maxValue);

/* =========================== Нечётный ISU ID ============================= */

// 1. Сортировка вставками по неубыванию, O(N^2).
// При arr == NULL или n <= 1 ничего не делает.
void insertionSort(int *arr, size_t n);

// 2. Сортировка слиянием подмассива arr[low..high] включительно, O(N log N).
// Важно: сортирует только диапазон [low..high] и не выходит за его пределы.
// При arr == NULL, low < 0 или low >= high ничего не делает.
void mergeSort(int *arr, int low, int high);

// 3. Поразрядная сортировка (LSD Radix Sort) для произвольных int (включая отрицательные), O(N).
// При arr == NULL или n <= 1 ничего не делает.
void radixSort(int *arr, size_t n);

#endif
