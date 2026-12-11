#include "lab3.h"
#include "variant.h"
#include <stdio.h>
#include <stdlib.h>

struct ListNode *createNode(int value){
    struct ListNode *newNode = malloc(sizeof(struct ListNode));
    if (newNode == NULL){
        return NULL;
    }
    newNode->data = value;
    newNode->next = NULL;
    return newNode;
}

//---------------------------------------------------------------------------------------------------------------

struct List *createList(void){
    struct List *list = malloc(sizeof(struct List));
    if (list == NULL){
        return NULL;
    }
    list->head = NULL;
    list->size = 0;
    return list;
}

int appendListItem(struct List *list, int value){
    if (list == NULL){
        return -1;
    }
    struct ListNode *newNode = malloc(sizeof(struct ListNode));
    if (newNode == NULL){
        return -1;
    }
    newNode->data = value;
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

int prependListItem(struct List *list, int value){
    if (list == NULL){
        return -1;
    }
    struct ListNode *newNode = createNode(value);
    if (newNode == NULL){
        return -1;
    }
    newNode->next = list->head;
    list->head = newNode;
    list->size++;
    return 0;
}

int insertListItem(struct List *list, int index, int value){
    if (list == NULL){
        return -1;
    }
    if (index < 0 || index > list->size){
        return -1;
    }
    struct ListNode *newNode = createNode(value);
    if (newNode == NULL){
        return -1;
    }
    if (index == 0){
        newNode->next = list->head;
        list->head = newNode;
    }
    if (index > 0){
        struct ListNode *current = list->head;
        for (int i = 0; i < index -1; i++){
            current = current->next;
        }
        newNode->next = current->next;
        current->next = newNode;
    }
    list->size++;
    return 0;
}

int popListItem(struct List *list, int index, int *value){
    if (list == NULL){
        return -1;
    }
    if (index < 0 || index >= list->size){
        return -1;
    }
    struct ListNode *current = list->head;
    struct ListNode *previous = NULL;
    for (int i = 0; i < index; i++){
        previous = current;
        current = current->next;
    }
    if (index == 0){
        list->head = current->next;
    } else{
        previous->next = current->next;
    }
    if (value != NULL){
        *value = current->data;
    }
    free(current);
    list->size--;
    return 0;
}

int findListItem(struct List *list, int value){
    if (list == NULL){
        return -1;
    }
    struct ListNode *current = list->head;
    int index = 0;
    while (current != NULL){
        if (current->data == value){
            return index;
        }
        current = current->next;
        index++;
    }
    return -1;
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

void printList(struct List *list){
    if (list == NULL){
        return;
    }
    struct ListNode *current = list->head;
    printf("[");
    while (current != NULL){
        printf("%d", current->data);
        if (current->next != NULL){
            printf(", ");
        }
        current = current->next;
    }
    printf("]\n");
}

int removeListDuplicates(struct List *list){
    if (list == NULL){
        return -1;
    }
    struct ListNode *current = list->head;
    while (current != NULL){
        struct ListNode *previous = current;
        struct ListNode *runner = current->next;
        while (runner != NULL){
            if (runner->data == current->data){
                struct ListNode *duplicate = runner;
                previous->next = runner->next;
                runner = runner->next;
                free(duplicate);
                list->size--;
            } else{
                previous = runner;
                runner = runner->next;
            }
        }
        current = current->next;
    }
    return 0;
}