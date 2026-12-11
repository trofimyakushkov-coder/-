# MANUAL — пошаговое демо: точка, кривая и односвязный список

> Это разогрев перед [лабораторной](README.md). В самой лабе храним просто `int`, а не точки, — но идея ровно та же: узел, данные и указатель на следующий.

# Односвязный список
Итак, рассмотрим задачу.   
Допустим, мы хотим создать некое приложение для работы с графикой.  
Конечно, на си мы никакое приложение для работы с графикой не осилим. Всё же "слона надо кушать по котлеткам".  

P.S.
Я это пишу не в прикол, попробуйте сделать какую-нибудь задачку из головы, без гпт. И вы поймёте что такое "понять на кончиках пальцев".  
Ну или можете выбрать делать всё по жизни тяп-ляп, на ваше усмотрение.

#### Моделирование предметной области
У нас есть несколько сущностей - Точка, Кривая.  
Точка - структура хранящая в себе x и y (координаты в декартовой системе)  
Кривая - некий набор точек идущих друг за другом  

Создадим структуру для описания точки:  
```c
struct Point {
    int x; // целочисленная переменная x
    int y;
};
```

Для описания кривой, нужно чуть более комплексно осмыслить понятие "кривой линии". Кривая - это массив упорядоченных точек (от начальной к конечной). Мы можем добавить точку в нашу кривую, или удалять точки "одна за другой". 

**Но именно как структура данных - односвязный список, это по сути некий узел, содержащий  информационное поле (поля), и указатель на следующий элемент!**

```c
struct LinkedList {
    struct Point data; // информационное поле
    struct LinkedList *next; // указатель на следующий элемент
};
```

В конечном итоге, наш файл `draw.h` будет похож на что-то вроде  
```c
struct Point {
    int x; 
    int y;
};

struct LinkedList {
    struct Point data;
    struct LinkedList *next;
};
```

В целом, на этом моделирование предметной области закончено, мы создали основные структуры данных. Давайте немного поиграемся с ними.  
Создадим файл `draw_test.c`.
1. Создадим точку и попробуем обратиться к её атрибутам
```c
#include <stdio.h>
#include "draw.h"

int main() {  
    printf("Start example of creation point: \n");
    struct Point p;
    p.x = 13;
    p.y = 24;
    printf("x=%d, y=%d \n", p.x, p.y);
    printf("Point created: \n\n");
}
```

Окей, теперь мы понимаем как можно организовывать простые типы данных в структуры
2. Создадим список и добавим созданную точку в список, обратимся к тем же атрибутам
```c
#include <stdio.h>
#include "draw.h"

int main() {  
    printf("Start example of creation point: \n");
    struct Point p;
    p.x = 13;
    p.y = 24;
    printf("x=%d, y=%d \n", p.x, p.y);
    printf("Point created: \n\n");
    

    printf("Creating simple list \n");
    struct LinkedList list;
    list.data = p;
    printf("My first point: x=%d, y=%d\n", list.data.x, list.data.y);
    printf("List first element created \n");    
}
```

3. Добавим новый узел и обратимся к его атрибутам и получим его координаты  
```c
#include <stdio.h>
#include "draw.h"

int main() {  
    printf("Start example of creation point: \n");
    struct Point p;
    p.x = 13;
    p.y = 24;
    printf("x=%d, y=%d \n", p.x, p.y);
    printf("Point created: \n\n");
    

    printf("Creating simple list \n");
    struct LinkedList list;
    list.data = p;
    printf("My first point: x=%d, y=%d\n", list.data.x, list.data.y);
    printf("List first element created \n");
    
    struct LinkedList second_node;
    struct Point second_point;
    second_point.x = 15;
    second_point.y = 26;
    second_node.data = second_point;
    list.next = &second_node;

    printf("Get all points \n");
    printf("My second point: x=%d, y=%d\n", list.next->data.x, list.next->data.y);
}
```

Итак, что мы видим?  
Что в целом, у нас есть некая модель данных и некая динамическая структура данных. Но с этим невозможно работать, крайне долго создавать всё это, неудобно читать код так как видно слишком много деталей реализации. Хочется немного абстрагироваться.

Посмотрим код внимательно и поймём как его можно организовать:
```c
#include <stdio.h>
#include "draw.h"

int main() {  
    printf("Start example of creation point: \n"); 
    struct Point p;  
    p.x = 13;  // мусор, хочу функцию которая бы сама создавала мне Point (поздравляю, вы прочувствовали что такое "конструктор")
    p.y = 24; // так кстати в лабах нельзя делать, прямое нарушение стайлгайда https://github.com/algo-2025/.github/blob/main/profile/do-donts.md
    printf("x=%d, y=%d \n", p.x, p.y); 
    printf("Point created: \n\n");
    

    printf("Creating simple list \n");
    struct LinkedList list; // мусор, хочу функцию которая бы мне создавала структуру и сама выделяла память
    list.data = p; 
    printf("My first point: x=%d, y=%d\n", list.data.x, list.data.y);
    printf("List first element created \n");
    
    struct LinkedList second_node; // самый мусорный мусор, хочу чтобы добавлять элементы было легко
    struct Point second_point;
    second_point.x = 15;
    second_point.y = 26;
    second_node.data = second_point;
    list.next = &second_node;

    printf("Get all points \n");
    printf("My second point: x=%d, y=%d\n", list.next->data.x, list.next->data.y);
}
```

Отлично, а теперь начнём с простого, создадим что-то вроде конструктора для нашей точки. Функция будет принимать два аргумента - x и y (координаты), а возвращать будет точку.  

```c
struct Point createPoint(int x, int y) {
    struct Point p;

    p.x = x;
    p.y = y;

    return p;
}
```

Далее сделаем то же самое для нашего списка:  

```c
struct LinkedList* newList(struct Point data) {
    struct LinkedList *node = (struct LinkedList*) malloc(sizeof(struct LinkedList)); // тут я надеюсь вам на лекции рассказали

    if (!node) {
        printf("Memory allocation failed!\n");
        exit(EXIT_FAILURE);
    }

    node->data = data;
    node->next = NULL; // башка должна указывать на NULL-pointer, чтобы мы в циклах допустим могли итерироваться пока node->next != NULL

    return node;
}
```
Дальше, добавим возможность удобненько добавить точку к нам в список  

```c
void appendItem(struct LinkedList *head, struct Point data) { 
    struct LinkedList *current = head;

    while (current->next != NULL) { // можно улучшить, сохранив ссылку на последний элемент в структуру
        current = current->next;
    }

    current->next = newList(data); // подумайте
}
```

Ну и конечно же, за собой память надо чистить!  
```c
void freeList(struct LinkedList *head) {
    struct LinkedList *current = head;

    while (current != NULL) {
        struct LinkedList *next = current->next;
        free(current);
        current = next;
    }
}
```

По итогу, наш пример преобразился в:  
```c
#include "draw.h"

int main() {  
    printf("Start example of creation point:\n");
    struct Point p = createPoint(13, 24);
    printf("x=%d, y=%d\n\n", p.x, p.y);

    printf("Creating simple list\n");
    struct LinkedList *list = newList(p);

    appendItem(list, createPoint(15, 26));
    appendItem(list, createPoint(17, 30));

    printf("List points:\n");
    struct LinkedList *current = list;

    int i = 1;
    while (current != NULL) {
        printf("Point %d: x=%d, y=%d\n", i++, current->data.x, current->data.y);
        current = current->next;
    }

    freeList(list);
    printf("\nAll memory freed.\n");
    return 0;
}
```

И мы можем делать так сколь угодно долго. 
Например я невзначай подсунул здесь симпатичную печать списка, можно это также вынести. Например:  


```c
void printList(struct LinkedList *head) {
    struct LinkedList *current = head;

    int i = 1;
    while (current != NULL) {
        printf("Point %d: x=%d, y=%d\n", i++, current->data.x, current->data.y);
        current = current->next;
    }
}
```

```c
#include "draw.h"

int main() {  
    printf("Start example of creation point:\n");
    struct Point p = createPoint(13, 24);
    printf("x=%d, y=%d\n\n", p.x, p.y);

    printf("Creating simple list\n");
    struct LinkedList *list = newList(p);

    appendItem(list, createPoint(15, 26));
    appendItem(list, createPoint(17, 30));

    printf("List points:\n"); 
    printList(list);
    freeList(list);
    printf("\nAll memory freed.\n");
    return 0;
}
```

Итак, с этим уже можно работать!  
У нас есть смоделированная предметная область, созданы структуры данных и функции для организации работы с ними. 
Далее мы можем например **посчитать сколько точек в кривой**:

```c
struct LinkedList *current = list; // для тех кто в танке, мы тут создаём указатель, который будет бегать по области памяти с исходным списком
int count = 0;

while (current != NULL) {
    count++;
    current = current -> next;
} ;

printf("Total number of points: %d", count); 
```


По сути на этом всё, вы можете поиграться с этим примером, по классике он лежит в папке [`example`](example). Вместе с командой для сборки.

Наигрались — возвращайтесь к [заданию](README.md).
