#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "lab2.h"

/* Вспомогательная конструкция, можно определить свой макрос */
void log_result(const char* task, const char* message) {
    printf("[%s] %s\n", task, message);
}

int main() {
    // ====== Задача 1: Чётное или нечётное ======
    log_result("Задача 1", "Начинаем тестирование");
    assert(is_even(4) == 1);
    assert(is_even(5) == 0);
    assert(is_even(0) == 1);
    assert(is_even(-2) == 1);
    assert(is_even(-3) == 0);
    log_result("Задача 1", "Все тесты пройдены");

    // ====== Задача 2: Максимум из трёх чисел ======
    log_result("Задача 2", "Начинаем тестирование");
    assert(max_of_three(3, 2, 1) == 3);
    assert(max_of_three(3, 7, 5) == 7);
    assert(max_of_three(2, 6, 10) == 10);
    assert(max_of_three(0, 0, 0) == 0);
    assert(max_of_three(2, 2, 2) == 2);
    assert(max_of_three(-1, -2, -3) == -1);
    assert(max_of_three(1, 2, 2) == 2);
    log_result("Задача 2", "Все тесты пройдены");

    // ====== Задача 3: Знак числа ======
    log_result("Задача 3", "Начинаем тестирование");
    assert(sign_of_number(1) == 1);
    assert(sign_of_number(-1) == -1);
    assert(sign_of_number(0) == 0);
    log_result("Задача 3", "Все тесты пройдены");

    // ====== Задача 4: Абсолютное значение ======
    log_result("Задача 4", "Начинаем тестирование");
    assert(absolute_value(1) == 1);
    assert(absolute_value(-1) == 1);
    assert(absolute_value(0) == 0);
    log_result("Задача 4", "Все тесты пройдены");

    // ====== Задача 5: Треугольник существует ======
    log_result("Задача 5", "Начинаем тестирование");
    assert(triangle_exists(6, 8, 10) == 1);
    assert(triangle_exists(1, 1, 1) == 1);
    assert(triangle_exists(0, 0, 0) == 0);
    assert(triangle_exists(1, 2, 3) == 0);
    log_result("Задача 5", "Все тесты пройдены");

    // ====== Задача 6: Класс оценок ======
    log_result("Задача 6", "Начинаем тестирование");
    assert(strcmp(get_grade(95), "отлично") == 0);
    assert(strcmp(get_grade(90), "хорошо") == 0);
    assert(strcmp(get_grade(65), "удовлетворительно") == 0);
    assert(strcmp(get_grade(2), "неудовлетворительно") == 0);
    assert(strcmp(get_grade(64), "неудовлетворительно") == 0);
    assert(strcmp(get_grade(77), "удовлетворительно") == 0);
    assert(strcmp(get_grade(78), "хорошо") == 0);
    assert(strcmp(get_grade(91), "отлично") == 0);
    log_result("Задача 6", "Все тесты пройдены");

    // ====== Задача 7: Евклидово расстояние ======
    log_result("Задача 7", "Начинаем тестирование");
    assert(euclidean_distance(0, 0, 3, 0) == 3);
    assert(euclidean_distance(0, 0, 0, 4) == 4);
    assert(euclidean_distance(0, 0, 3, 4) == 5);
    assert(euclidean_distance(2, 3, 2, 3) == 0);
    assert(euclidean_distance(-1, -1, 2, 3) == 5);
    log_result("Задача 7", "Все тесты пройдены");

    // ====== Задача 8: Манхэттенское расстояние ======
    log_result("Задача 8", "Начинаем тестирование");
    assert(manhattan_distance(0, 0, 3, 0) == 3);
    assert(manhattan_distance(0, 0, 0, 4) == 4);
    assert(manhattan_distance(1, 2, 4, 6) == 7);
    assert(manhattan_distance(2, 3, 2, 3) == 0);
    assert(manhattan_distance(-1, -2, 2, 2) == 7);
    log_result("Задача 8", "Все тесты пройдены");

    // ====== Задача 9: Среднее простых чисел ======
    log_result("Задача 9", "Начинаем тестирование");
    assert(average_primes_in_interval(2, 7) == 4.25);
    assert(average_primes_in_interval(10, 11) == 11);
    assert(average_primes_in_interval(8, 10) == 0);
    assert(average_primes_in_interval(5, 5) == 5);
    assert(average_primes_in_interval(-3, 1) == 0);
    assert(average_primes_in_interval(2, 3) == 2.5);
    log_result("Задача 9", "Все тесты пройдены");

    // ====== Задача 10: Кратные числа ======
    log_result("Задача 10", "Начинаем тестирование");
    assert(count_multiples(1, 10, 3) == 3);
    assert(count_multiples(1, 10, 1) == 10);
    assert(count_multiples(1, 5, 7) == 0);
    assert(count_multiples(6, 6, 3) == 1);
    assert(count_multiples(-6, -1, 2) == 3);
    log_result("Задача 10", "Все тесты пройдены");

    // ====== Задача 11: Високосный год ======
    log_result("Задача 11", "Начинаем тестирование");
    assert(is_leap_year(2024) == 1);
    assert(is_leap_year(2023) == 0);
    assert(is_leap_year(1900) == 0);
    assert(is_leap_year(2000) == 1);
    assert(is_leap_year(2028) == 1);
    log_result("Задача 11", "Все тесты пройдены");

    // ====== Задача 12: Сезон по месяцу ======
    log_result("Задача 12", "Начинаем тестирование");
    assert(strcmp(season_by_month(1), "зима") == 0);
    assert(strcmp(season_by_month(3), "весна") == 0);
    assert(strcmp(season_by_month(7), "лето") == 0);
    assert(strcmp(season_by_month(10), "осень") == 0);
    assert(strcmp(season_by_month(12), "зима") == 0);
    assert(strcmp(season_by_month(0), "некорректно") == 0);
    assert(strcmp(season_by_month(13), "некорректно") == 0);
    log_result("Задача 12", "Все тесты пройдены");

    // ====== Задача 13: День недели ======
    log_result("Задача 13", "Начинаем тестирование");
    assert(strcmp(day_of_week(1), "понедельник") == 0);
    assert(strcmp(day_of_week(2), "вторник") == 0);
    assert(strcmp(day_of_week(3), "среда") == 0);
    assert(strcmp(day_of_week(4), "четверг") == 0);
    assert(strcmp(day_of_week(5), "пятница") == 0);
    assert(strcmp(day_of_week(6), "суббота") == 0);
    assert(strcmp(day_of_week(7), "воскресенье") == 0);
    assert(strcmp(day_of_week(8), "некорректно") == 0);
    assert(strcmp(day_of_week(0), "некорректно") == 0);
    log_result("Задача 13", "Все тесты пройдены");

    // ====== Задача 14: Подсчёт цифр ======
    log_result("Задача 14", "Начинаем тестирование");
    assert(count_digits(1) == 1);
    assert(count_digits(12) == 2);
    assert(count_digits(123) == 3);
    assert(count_digits(0) == 1);
    assert(count_digits(-123) == 3);
    log_result("Задача 14", "Все тесты пройдены");

    // ====== Задача 15: Реверс числа ======
    log_result("Задача 15", "Начинаем тестирование");
    assert(reverse_number(123) == 321);
    assert(reverse_number(4567) == 7654);
    assert(reverse_number(1) == 1);
    assert(reverse_number(0) == 0);
    assert(reverse_number(100) == 1);
    assert(reverse_number(-123) == -321);
    log_result("Задача 15", "Все тесты пройдены");

    printf("Все тесты пройдены успешно!\n");
    return 0;
}
