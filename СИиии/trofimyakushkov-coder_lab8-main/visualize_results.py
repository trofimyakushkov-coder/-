#!/usr/bin/env python3
"""
Шаблон визуализации результатов benchmark.c для lab8.

Ожидает файлы формата results/<algo>_<dist>_<size>.txt (одно число в мс на строку).
Строит:
  1) boxplot для каждого доступного размера N;
  2) график зависимости времени от N (в линейном и логарифмическом масштабах)
     с полосой ± std и квадратичной экстраполяцией O(N^2) до N = 1 000 000.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

RESULTS_DIR = Path("results")

# Порядок алгоритмов и подписи для графиков (автоматически берутся те, чьи файлы найдены)
ALGOS = [
    ("bubble_sort", "Bubble Sort O(N^2)", "lightblue"),
    ("insertion_sort", "Insertion Sort O(N^2)", "lightblue"),
    ("quick_sort", "Quick Sort O(N log N)", "lightgreen"),
    ("merge_sort", "Merge Sort O(N log N)", "lightgreen"),
    ("counting_sort", "Counting Sort O(N)", "lightcoral"),
    ("radix_sort", "Radix Sort O(N)", "lightcoral"),
    ("stdlib_qsort", "qsort (stdlib)", "khaki"),
    ("std_sort", "std::sort (C++)", "plum"),
    ("std_stable_sort", "std::stable_sort (C++)", "wheat"),
]

SIZES = [1000, 10000, 100000, 1000000]


def load_series(algo: str, dist: str, size: int) -> np.ndarray | None:
    path = RESULTS_DIR / f"{algo}_{dist}_{size}.txt"
    if not path.exists():
        return None
    data = np.loadtxt(path)
    return np.atleast_1d(data)


def plot_boxplots(dist: str = "random") -> None:
    for size in SIZES:
        datasets = []
        labels = []
        colors = []
        for algo, label, color in ALGOS:
            arr = load_series(algo, dist, size)
            if arr is not None and len(arr) > 0:
                datasets.append(arr)
                labels.append(label)
                colors.append(color)

        if not datasets:
            continue

        fig, ax = plt.subplots(figsize=(9, 5))
        bp = ax.boxplot(datasets, tick_labels=labels, patch_artist=True)
        for patch, color in zip(bp["boxes"], colors):
            patch.set_facecolor(color)

        ax.set_title(f"Сравнение сортировок ({dist}, N={size})")
        ax.set_ylabel("Время выполнения (мс)")
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.xticks(rotation=15, ha="right")
        plt.tight_layout()
        out_path = RESULTS_DIR / f"boxplot_{dist}_{size}.png"
        plt.savefig(out_path, dpi=150)
        plt.close(fig)
        print(f"Сохранён график: {out_path}")


def plot_scaling(dist: str = "random") -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    for algo, label, _ in ALGOS:
        xs, means, stds = [], [], []
        for size in SIZES:
            arr = load_series(algo, dist, size)
            if arr is not None and len(arr) > 0:
                xs.append(size)
                means.append(float(np.mean(arr)))
                stds.append(float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0)

        if not xs:
            continue

        xs_arr = np.array(xs, dtype=float)
        means_arr = np.array(means, dtype=float)
        stds_arr = np.array(stds, dtype=float)

        for ax in axes:
            line, = ax.plot(xs_arr, means_arr, marker="o", label=label)
            ax.fill_between(
                xs_arr,
                np.maximum(means_arr - stds_arr, 1e-6),
                means_arr + stds_arr,
                alpha=0.18,
                color=line.get_color(),
            )

        # Если для квадратичной сортировки нет точки N = 1 000 000, строим экстраполяцию T(N) = c * N^2
        if algo in ("bubble_sort", "insertion_sort") and 1000000 not in xs and len(xs) >= 1:
            n_ref = xs_arr[-1]
            t_ref = means_arr[-1]
            s_ref = stds_arr[-1]
            n_extrap = np.array([n_ref, 1000000.0])
            scale = (n_extrap / n_ref) ** 2
            t_extrap = t_ref * scale
            s_extrap = s_ref * scale
            for ax in axes:
                ax.plot(n_extrap, t_extrap, linestyle="--", color="gray",
                        label=f"{label} (экстраполяция)")
                ax.fill_between(
                    n_extrap,
                    np.maximum(t_extrap - s_extrap, 1e-6),
                    t_extrap + s_extrap,
                    alpha=0.1,
                    color="gray",
                )

    axes[0].set_title(f"Зависимость времени от N ({dist}, линейная шкала)")
    axes[0].set_xlabel("N")
    axes[0].set_ylabel("Время (мс)")
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend(fontsize=8)

    axes[1].set_title(f"Зависимость времени от N ({dist}, log-log)")
    axes[1].set_xlabel("N")
    axes[1].set_ylabel("Время (мс)")
    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].grid(True, which="both", linestyle="--", alpha=0.5)
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    out_path = RESULTS_DIR / f"scaling_{dist}.png"
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"Сохранён график: {out_path}")


if __name__ == "__main__":
    if not RESULTS_DIR.exists():
        print("Каталог results/ не найден. Сначала запустите ./benchmark")
    else:
        plot_boxplots("random")
        plot_scaling("random")
