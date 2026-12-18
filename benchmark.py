import os
import time
import matplotlib.pyplot as plt

from models import load_orders_from_csv
from sorting import insertion_sort, merge_sort, quick_sort
from knapsack import knapsack_dp, knapsack_greedy
from scheduling import schedule_moore_hodgson, schedule_edf, schedule_fcfs
from main import run_pipeline
from phase2_builtin import (
    sort_builtin,
    knapsack_builtin,
    schedule_builtin,
    run_pipeline_builtin,
)

os.makedirs("charts", exist_ok=True)
SIZES = [100, 1000, 10000, 50000, 100000]


def measure(func, *args, **kwargs):
    t0 = time.perf_counter()
    func(*args, **kwargs)
    return time.perf_counter() - t0


# ۱. بنچمارک مرتب‌سازی روی اندازه‌های 100 تا 100,000 (داده‌های تصادفی)
def benchmark_sorting():
    print("\n=== 1. Sorting Benchmark (Random Data) ===")
    t_merge, t_quick, t_builtin = [], [], []

    for n in SIZES:
        orders = load_orders_from_csv(f"data/orders_{n}.csv")
        tm = measure(merge_sort, orders, "combined")
        tq = measure(quick_sort, orders, "combined")
        tb = measure(sort_builtin, orders, "combined")

        t_merge.append(tm)
        t_quick.append(tq)
        t_builtin.append(tb)
        print(f"n={n:6d} | Merge: {tm:.4f}s | Quick: {tq:.4f}s | Builtin sorted(): {tb:.4f}s")

    plt.figure()
    plt.plot(SIZES, t_merge, marker="o", label="Merge Sort (Manual)")
    plt.plot(SIZES, t_quick, marker="s", label="Quick Sort (Manual)")
    plt.plot(SIZES, t_builtin, marker="^", label="Python sorted() (Phase 2)")
    plt.title("Sorting Time vs Input Size (Random Data)")
    plt.xlabel("Number of Orders (n)")
    plt.ylabel("Time (seconds)")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/1_sorting_sizes.png")
    plt.close()


# ۲. مقایسه مرتب‌سازی‌ها روی داده‌های تصادفی، مرتب و معکوس (n=1000)
# نکته: Insertion Sort چون O(n^2) است روی n=1000 مقایسه می‌شود تا زمان اجرا معقول بماند
def benchmark_sorting_cases():
    print("\n=== 2. Sorting Cases: Random vs Sorted vs Reversed (n=1000) ===")
    random_data = load_orders_from_csv("data/orders_1000.csv")
    sorted_data = sort_builtin(random_data, "combined")
    reversed_data = sorted_data[::-1]

    cases = {"Random": random_data, "Sorted": sorted_data, "Reversed": reversed_data}
    algos = {
        "Insertion": insertion_sort,
        "Merge": merge_sort,
        "Quick": quick_sort,
        "Builtin": sort_builtin,
    }

    results = {name: [] for name in algos}
    for case_name, data in cases.items():
        row = []
        for alg_name, func in algos.items():
            t = measure(func, data, "combined")
            results[alg_name].append(t)
            row.append(f"{alg_name}: {t:.5f}s")
        print(f"{case_name:8s} | " + " | ".join(row))

    x = range(len(cases))
    width = 0.2
    plt.figure()
    for idx, (alg_name, times) in enumerate(results.items()):
        plt.bar([p + idx * width for p in x], times, width=width, label=alg_name)
    plt.xticks([p + 1.5 * width for p in x], list(cases.keys()))
    plt.title("Sorting Algorithms on Random / Sorted / Reversed (n=1000)")
    plt.ylabel("Time (seconds)")
    plt.legend()
    plt.grid(axis="y")
    plt.savefig("charts/2_sorting_cases.png")
    plt.close()


# ۳. بنچمارک کوله‌پشتی (DP دستی vs حریصانه vs مرحله دوم)
def benchmark_knapsack():
    print("\n=== 3. Knapsack Benchmark (W=150) ===")
    all_orders = load_orders_from_csv("data/orders_10000.csv")
    k_sizes = [100, 500, 1000, 2000]
    W = 150
    t_dp, t_greedy, t_builtin = [], [], []

    for n in k_sizes:
        subset = all_orders[:n]
        td = measure(knapsack_dp, subset, W)
        tg = measure(knapsack_greedy, subset, W)
        tb = measure(knapsack_builtin, subset, W)

        t_dp.append(td)
        t_greedy.append(tg)
        t_builtin.append(tb)
        print(f"n={n:4d}, W={W} | DP (2D): {td:.4f}s | Builtin (1D): {tb:.4f}s | Greedy: {tg:.4f}s")

    plt.figure()
    plt.plot(k_sizes, t_dp, marker="o", label="0/1 Knapsack DP (Phase 1)")
    plt.plot(k_sizes, t_builtin, marker="^", label="0/1 Knapsack 1D (Phase 2)")
    plt.plot(k_sizes, t_greedy, marker="s", label="Greedy Ratio")
    plt.title(f"Knapsack Execution Time (W={W})")
    plt.xlabel("Number of Orders (n)")
    plt.ylabel("Time (seconds)")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/3_knapsack.png")
    plt.close()


# ۴. بنچمارک زمان‌بندی روی اندازه‌های 100 تا 100,000
def benchmark_scheduling():
    print("\n=== 4. Scheduling Benchmark (100 to 100,000) ===")
    t_mh, t_edf, t_fcfs, t_builtin = [], [], [], []

    for n in SIZES:
        orders = load_orders_from_csv(f"data/orders_{n}.csv")
        tmh = measure(schedule_moore_hodgson, orders)
        tedf = measure(schedule_edf, orders)
        tfcfs = measure(schedule_fcfs, orders)
        tb = measure(schedule_builtin, orders)

        t_mh.append(tmh)
        t_edf.append(tedf)
        t_fcfs.append(tfcfs)
        t_builtin.append(tb)
        print(f"n={n:6d} | Moore-Hodgson: {tmh:.4f}s | EDF: {tedf:.4f}s | FCFS: {tfcfs:.4f}s | Builtin: {tb:.4f}s")

    plt.figure()
    plt.plot(SIZES, t_mh, marker="o", label="Moore-Hodgson (Manual)")
    plt.plot(SIZES, t_edf, marker="s", label="EDF (Manual)")
    plt.plot(SIZES, t_fcfs, marker="d", label="FCFS (Manual)")
    plt.plot(SIZES, t_builtin, marker="^", label="Moore-Hodgson Builtin (Phase 2)")
    plt.title("Scheduling Time vs Input Size")
    plt.xlabel("Number of Orders (n)")
    plt.ylabel("Time (seconds)")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/4_scheduling.png")
    plt.close()


# ۵. مقایسه کلی سامانه یکپارچه: مرحله اول (دستی) در برابر مرحله دوم (آماده)
def benchmark_phases():
    print("\n=== 5. Full Pipeline: Phase 1 (Manual) vs Phase 2 (Built-in) ===")
    p_sizes = [100, 1000, 10000]
    W = 50
    t_p1, t_p2 = [], []

    for n in p_sizes:
        path = f"data/orders_{n}.csv"
        r1 = run_pipeline(path, capacity=W, sort_algo="merge", save_files=False)
        r2 = run_pipeline_builtin(path, capacity=W, save_files=False)

        t_p1.append(r1["total_time"])
        t_p2.append(r2["total_time"])
        speedup = r1["total_time"] / r2["total_time"] if r2["total_time"] > 0 else 0
        print(f"n={n:5d}, W={W} | Phase 1: {r1['total_time']:.4f}s | Phase 2: {r2['total_time']:.4f}s | Speedup: {speedup:.2f}x")

    plt.figure()
    plt.plot(p_sizes, t_p1, marker="o", label="Phase 1 (Manual)")
    plt.plot(p_sizes, t_p2, marker="^", label="Phase 2 (Built-in)")
    plt.title(f"Full System Comparison: Phase 1 vs Phase 2 (W={W})")
    plt.xlabel("Number of Orders (n)")
    plt.ylabel("Total Time (seconds)")
    plt.legend()
    plt.grid(True)
    plt.savefig("charts/5_phase1_vs_phase2.png")
    plt.close()


if __name__ == "__main__":
    benchmark_sorting()
    benchmark_sorting_cases()
    benchmark_knapsack()
    benchmark_scheduling()
    benchmark_phases()
    print("\nAll benchmarks finished! Charts saved in 'charts/' folder.")