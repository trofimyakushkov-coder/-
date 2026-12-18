// Шаблон для дополнительного задания: сравнение со стандартными сортировками C++.
// Сборка и запуск:
//   g++ -O2 -std=c++17 -Wall -Wextra -o cpp_compare cpp_compare.cpp
//   ./cpp_compare

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>

namespace fs = std::filesystem;

static void measureCppSort(const std::string &name, bool stable, std::size_t size,
                           int iterations, std::mt19937 &rng) {
    fs::create_directories("results");
    std::string path = "results/" + name + "_random_" + std::to_string(size) + ".txt";
    std::ofstream out(path);

    std::uniform_int_distribution<int> dist(0, 100000);
    double totalMs = 0.0;

    for (int iter = 0; iter < iterations; iter++) {
        std::vector<int> vec(size);
        for (std::size_t i = 0; i < size; i++) {
            vec[i] = dist(rng);
        }

        auto t0 = std::chrono::steady_clock::now();
        if (stable) {
            std::stable_sort(vec.begin(), vec.end());
        } else {
            std::sort(vec.begin(), vec.end());
        }
        auto t1 = std::chrono::steady_clock::now();

        double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        totalMs += ms;
        out << ms << "\n";
    }

    std::cout << name << " | N=" << size << " | avg=" << (totalMs / iterations)
              << " ms -> " << path << "\n";
}

int main() {
    std::mt19937 rng(2026);
    const std::size_t sizes[] = {1000, 10000, 100000, 1000000};
    const int iters[] = {100, 100, 50, 50};

    for (std::size_t i = 0; i < 4; i++) {
        measureCppSort("std_sort", false, sizes[i], iters[i], rng);
        measureCppSort("std_stable_sort", true, sizes[i], iters[i], rng);
    }
    return 0;
}
