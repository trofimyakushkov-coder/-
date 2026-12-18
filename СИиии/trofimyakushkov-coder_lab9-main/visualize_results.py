#!/usr/bin/env python3
"""
Визуализация результатов benchmark.c для lab9.

Читает файлы из results/:
  - cluster_k<K>_n<N>.txt
  - np_subset_sum_n<N>.txt / np_tsp_n<N>.txt
  - feature_selection_mae.txt

Строит:
  1) results/clustering_scaling.png — рост времени кластеризации (линейная и log-шкала) + экстраполяция c * k^N;
  2) results/clustering_boxplot.png — boxplot времени для наибольшего доступного N при k = 2, 3, 4;
  3) results/np_task_scaling.png    — рост времени Subset Sum O(2^N) или TSP O((N-1)!);
  4) results/feature_selection_mae.png — динамика MAE при удалении признаков WineQT.
"""

import re
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

RESULTS_DIR = Path("results")


def load_cluster_series() -> dict[int, list[tuple[int, np.ndarray]]]:
    by_k: dict[int, list[tuple[int, np.ndarray]]] = {}
    for path in sorted(RESULTS_DIR.glob("cluster_k*_n*.txt")):
        m = re.match(r"cluster_k(\d+)_n(\d+)\.txt$", path.name)
        if not m:
            continue
        k, n = int(m.group(1)), int(m.group(2))
        arr = np.atleast_1d(np.loadtxt(path))
        if arr.size > 0:
            by_k.setdefault(k, []).append((n, arr))
    for k in by_k:
        by_k[k].sort(key=lambda item: item[0])
    return by_k


def plot_clustering() -> None:
    by_k = load_cluster_series()
    if not by_k:
        return

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for k, series in sorted(by_k.items()):
        ns = np.array([n for n, _ in series], dtype=float)
        means = np.array([np.mean(arr) for _, arr in series], dtype=float)
        stds = np.array([np.std(arr, ddof=1) if arr.size > 1 else 0.0 for _, arr in series], dtype=float)

        for ax in axes:
            line, = ax.plot(ns, means, marker="o", label=f"k = {k}")
            ax.fill_between(
                ns,
                np.maximum(means - stds, 1e-6),
                means + stds,
                alpha=0.18,
                color=line.get_color(),
            )

        # Экстраполяция c * k^N по последней точке
        c = means[-1] / (k ** ns[-1])
        ext_n = np.arange(ns[-1], ns[-1] + 4)
        axes[1].plot(
            ext_n,
            c * (k ** ext_n),
            linestyle="--",
            color=line.get_color(),
            alpha=0.75,
            label=f"k={k} экстраполяция O({k}^N)",
        )

    axes[0].set_title("Кластеризация полным перебором (линейная шкала)")
    axes[0].set_xlabel("Число элементов N")
    axes[0].set_ylabel("Время (мс)")
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend()

    axes[1].set_title("Кластеризация (log-шкала и экстраполяция)")
    axes[1].set_xlabel("Число элементов N")
    axes[1].set_ylabel("Время (мс)")
    axes[1].set_yscale("log")
    axes[1].grid(True, which="both", linestyle="--", alpha=0.5)
    axes[1].legend()

    plt.tight_layout()
    out = RESULTS_DIR / "clustering_scaling.png"
    plt.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Сохранён график: {out}")

    # Boxplot по максимальному N для каждого k
    datasets, labels = [], []
    for k, series in sorted(by_k.items()):
        n_max, arr = series[-1]
        datasets.append(arr)
        labels.append(f"k={k}, N={n_max}")
    if datasets:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        bp = ax.boxplot(datasets, tick_labels=labels, patch_artist=True)
        for patch in bp["boxes"]:
            patch.set_facecolor("lightblue")
        ax.set_title("Разброс времени кластеризации на максимальном N")
        ax.set_ylabel("Время (мс)")
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        out_bp = RESULTS_DIR / "clustering_boxplot.png"
        plt.savefig(out_bp, dpi=150)
        plt.close(fig)
        print(f"Сохранён график: {out_bp}")


def plot_variant_np_task() -> None:
    patterns = [
        ("np_subset_sum_n*.txt", r"np_subset_sum_n(\d+)\.txt$", "Subset Sum O(2^N)"),
        ("np_tsp_n*.txt", r"np_tsp_n(\d+)\.txt$", "TSP O((N-1)!)"),
    ]
    for glob_pat, regex, title in patterns:
        items = []
        for path in sorted(RESULTS_DIR.glob(glob_pat)):
            m = re.match(regex, path.name)
            if m:
                arr = np.atleast_1d(np.loadtxt(path))
                if arr.size > 0:
                    items.append((int(m.group(1)), float(np.mean(arr))))
        if not items:
            continue
        items.sort(key=lambda x: x[0])
        ns = np.array([x[0] for x in items], dtype=float)
        means = np.array([x[1] for x in items], dtype=float)

        fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
        axes[0].plot(ns, means, marker="o", color="tab:red")
        axes[0].set_title(f"{title} — линейная шкала")
        axes[0].set_xlabel("N")
        axes[0].set_ylabel("Время (мс)")
        axes[0].grid(True, linestyle="--", alpha=0.5)

        axes[1].plot(ns, np.maximum(means, 1e-6), marker="o", color="tab:red")
        axes[1].set_yscale("log")
        axes[1].set_title(f"{title} — log-шкала")
        axes[1].set_xlabel("N")
        axes[1].set_ylabel("Время (мс)")
        axes[1].grid(True, which="both", linestyle="--", alpha=0.5)

        plt.tight_layout()
        out = RESULTS_DIR / "np_task_scaling.png"
        plt.savefig(out, dpi=150)
        plt.close(fig)
        print(f"Сохранён график: {out}")


def plot_feature_selection() -> None:
    path = RESULTS_DIR / "feature_selection_mae.txt"
    if not path.exists():
        return
    counts, maes, tags = [], [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split(maxsplit=2)
        if len(parts) >= 2:
            counts.append(int(parts[0]))
            maes.append(float(parts[1]))
            tags.append(parts[2] if len(parts) > 2 else "")
    if not counts:
        return

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(counts, maes, marker="o", linewidth=2, label="MAE (5-fold CV)")
    threshold = maes[0] * 1.10
    ax.axhline(threshold, color="crimson", linestyle="--", label=f"+10% порог ({threshold:.4f})")
    ax.invert_xaxis()
    ax.set_title("Зависимость MAE от количества признаков (WineQT)")
    ax.set_xlabel("Количество оставшихся признаков")
    ax.set_ylabel("MAE")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()

    for c, m_val, tag in zip(counts, maes, tags):
        if tag and tag != "baseline":
            ax.annotate(
                f"-{tag}",
                (c, m_val),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=7,
                rotation=20,
            )

    plt.tight_layout()
    out = RESULTS_DIR / "feature_selection_mae.png"
    plt.savefig(out, dpi=150)
    plt.close(fig)
    print(f"Сохранён график: {out}")


if __name__ == "__main__":
    if not RESULTS_DIR.exists():
        print("Папка results/ не найдена. Сначала запустите ./benchmark")
    else:
        plot_clustering()
        plot_variant_np_task()
        plot_feature_selection()
