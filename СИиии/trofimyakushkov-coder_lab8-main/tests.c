#include "lab8.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

// Это только открытые примеры. Закрытые тесты проверяют гораздо больше — дописывайте свои.

static void assertArraysEqual(const int *a, const int *b, size_t n) {
    for (size_t i = 0; i < n; i++) {
        assert(a[i] == b[i]);
    }
}

#if ISU_ID % 2 == 0

static void testEvenVariantExamples(void) {
    // 1. bubbleSort
    int a1[] = {5, 1, 4, 2, 8, -3, 2};
    int exp1[] = {-3, 1, 2, 2, 4, 5, 8};
    bubbleSort(a1, 7);
    assertArraysEqual(a1, exp1, 7);

    bubbleSort(NULL, 5);
    int single = 42;
    bubbleSort(&single, 1);
    assert(single == 42);

    // 2. quickSort (включая проверку изоляции диапазона [low..high])
    int a2[] = {99, 5, 2, 8, 1, -99};
    int exp2[] = {99, 1, 2, 5, 8, -99};
    quickSort(a2, 1, 4);
    assertArraysEqual(a2, exp2, 6);

    quickSort(NULL, 0, 3);
    quickSort(a2, 4, 1);   // low > high — ничего не меняется
    assertArraysEqual(a2, exp2, 6);

    // 3. countingSort (элементы в [0, maxValue])
    int a3[] = {4, 2, 2, 8, 3, 3, 1, 0};
    int exp3[] = {0, 1, 2, 2, 3, 3, 4, 8};
    countingSort(a3, 8, 8);
    assertArraysEqual(a3, exp3, 8);

    countingSort(NULL, 5, 10);
    countingSort(a3, 8, -1);  // некорректный maxValue — ничего не меняется
    assertArraysEqual(a3, exp3, 8);
}

#else

static void testOddVariantExamples(void) {
    // 1. insertionSort
    int a1[] = {5, 1, 4, 2, 8, -3, 2};
    int exp1[] = {-3, 1, 2, 2, 4, 5, 8};
    insertionSort(a1, 7);
    assertArraysEqual(a1, exp1, 7);

    insertionSort(NULL, 5);
    int single = 42;
    insertionSort(&single, 1);
    assert(single == 42);

    // 2. mergeSort (включая проверку изоляции диапазона [low..high])
    int a2[] = {99, 5, 2, 8, 1, -99};
    int exp2[] = {99, 1, 2, 5, 8, -99};
    mergeSort(a2, 1, 4);
    assertArraysEqual(a2, exp2, 6);

    mergeSort(NULL, 0, 3);
    mergeSort(a2, 4, 1);   // low > high — ничего не меняется
    assertArraysEqual(a2, exp2, 6);

    // 3. radixSort (включая отрицательные числа)
    int a3[] = {170, -45, 75, -90, 802, 24, 2, 0, -45};
    int exp3[] = {-90, -45, -45, 0, 2, 24, 75, 170, 802};
    radixSort(a3, 9);
    assertArraysEqual(a3, exp3, 9);

    radixSort(NULL, 5);
    int single2 = -7;
    radixSort(&single2, 1);
    assert(single2 == -7);
}

#endif

int main(void) {
#if ISU_ID % 2 == 0
    testEvenVariantExamples();
    puts("Открытые тесты lab8 (чётный вариант: bubble/quick/counting) пройдены");
#else
    testOddVariantExamples();
    puts("Открытые тесты lab8 (нечётный вариант: insertion/merge/radix) пройдены");
#endif
    return 0;
}
