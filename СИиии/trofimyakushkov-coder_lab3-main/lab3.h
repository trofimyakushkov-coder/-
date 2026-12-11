#ifndef LAB3_H
#define LAB3_H

struct Vector {
    int *data;     // непрерывный блок памяти под элементы
    int size;      // сколько элементов лежит сейчас
    int capacity;  // под сколько элементов выделена память
};

struct ListNode {
    int data;
    struct ListNode *next;
};

struct List {
    struct ListNode *head;  // первый узел, NULL — список пуст
    int size;               // сколько узлов в списке
};

/* ============================ Чётный ISU ID ============================== */

struct Vector *createVector(int capacity);
int appendVectorItem(struct Vector *vector, int value);
int prependVectorItem(struct Vector *vector, int value);
int insertVectorItem(struct Vector *vector, int index, int value);
int popVectorItem(struct Vector *vector, int index, int *value);
int findVectorItem(struct Vector *vector, int value);
void freeVector(struct Vector *vector);
void printVector(struct Vector *vector);
int removeVectorDuplicates(struct Vector *vector);

/* =========================== Нечётный ISU ID ============================= */

struct List *createList(void);
int appendListItem(struct List *list, int value);
int prependListItem(struct List *list, int value);
int insertListItem(struct List *list, int index, int value);
int popListItem(struct List *list, int index, int *value);
int findListItem(struct List *list, int value);
void freeList(struct List *list);
void printList(struct List *list);
int removeListDuplicates(struct List *list);

#endif
