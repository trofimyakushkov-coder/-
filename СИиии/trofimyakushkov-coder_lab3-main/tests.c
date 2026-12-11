#include "lab3.h"
#include "variant.h"
#include <assert.h>
#include <stdio.h>

// Это только примеры. Закрытые тесты проверяют гораздо больше — дописывайте свои.

#if ISU_ID % 2 == 0

void testVectorExample(void) {
    struct Vector *vector = createVector(0);
    assert(vector != NULL);
    assert(vector->size == 0);

    assert(appendVectorItem(vector, 5) == 0);
    assert(appendVectorItem(vector, 9) == 0);
    assert(prependVectorItem(vector, 1) == 0);
    assert(insertVectorItem(vector, 2, 7) == 0);
    // [1, 5, 7, 9]
    assert(vector->size == 4);
    assert(vector->data[0] == 1);
    assert(vector->data[2] == 7);
    printVector(vector);

    assert(findVectorItem(vector, 7) == 2);
    assert(findVectorItem(vector, 100) == -1);

    int value = 0;
    assert(popVectorItem(vector, 0, &value) == 0);
    assert(value == 1);
    assert(vector->size == 3);
    assert(popVectorItem(vector, 3, &value) == -1);

    freeVector(vector);
}

void testVectorDuplicates(void) {
    int numbers[] = {5, 2, 5, 1, 2, 9};
    struct Vector *vector = createVector(0);
    for (int i = 0; i < 6; i++) {
        appendVectorItem(vector, numbers[i]);
    }
    assert(removeVectorDuplicates(vector) == 0);
    printVector(vector); // [5, 2, 1, 9]
    assert(vector->size == 4);
    freeVector(vector);
}

#else

void testListExample(void) {
    struct List *list = createList();
    assert(list != NULL);
    assert(list->head == NULL);
    assert(list->size == 0);

    assert(appendListItem(list, 5) == 0);
    assert(appendListItem(list, 9) == 0);
    assert(prependListItem(list, 1) == 0);
    assert(insertListItem(list, 2, 7) == 0);
    // [1, 5, 7, 9]
    assert(list->size == 4);
    assert(list->head->data == 1);
    assert(list->head->next->next->data == 7);
    printList(list);

    assert(findListItem(list, 7) == 2);
    assert(findListItem(list, 100) == -1);

    int value = 0;
    assert(popListItem(list, 0, &value) == 0);
    assert(value == 1);
    assert(list->size == 3);
    assert(popListItem(list, 3, &value) == -1);

    freeList(list);
}

void testListDuplicates(void) {
    int numbers[] = {5, 2, 5, 1, 2, 9};
    struct List *list = createList();
    for (int i = 0; i < 6; i++) {
        appendListItem(list, numbers[i]);
    }
    assert(removeListDuplicates(list) == 0);
    printList(list); // [5, 2, 1, 9]
    assert(list->size == 4);
    freeList(list);
}

#endif

int main(void) {
#if ISU_ID % 2 == 0
    testVectorExample();
    testVectorDuplicates();
#else
    testListExample();
    testListDuplicates();
#endif
    puts("Открытые тесты lab3 пройдены");
    return 0;
}
