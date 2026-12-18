import heapq
import os
import time
import zlib
from models import load_orders_from_csv
from sorting import get_key_func
from scheduling import _build_timeline
from main import build_report_text, run_pipeline


# ۱. مرتب‌سازی با تابع آماده sorted پایتون (Timsort)
def sort_builtin(orders, criterion="combined"):
    return sorted(orders, key=get_key_func(criterion))


# ۲. کوله‌پشتی ۰ و ۱ بهینه‌شده (آرایه یک‌بعدی بدون جدول دوبعدی)
def knapsack_builtin(orders, capacity):
    dp = [0] * (capacity + 1)
    mask = [0] * (capacity + 1)

    for i, order in enumerate(orders):
        res = order.resource
        prof = order.profit
        bit = 1 << i
        for w in range(capacity, res - 1, -1):
            candidate = dp[w - res] + prof
            if candidate > dp[w]:
                dp[w] = candidate
                mask[w] = mask[w - res] | bit

    best_mask = mask[capacity]
    best_orders = [orders[i] for i in range(len(orders)) if best_mask & (1 << i)]
    return {
        "selected_orders": best_orders,
        "total_profit": dp[capacity],
        "total_resource": sum(o.resource for o in best_orders),
    }


# ۳. زمان‌بندی Moore-Hodgson با sorted و heapq آماده پایتون
def schedule_builtin(orders):
    sorted_orders = sorted(orders, key=get_key_func("deadline"))
    max_heap = []
    current_time = 0
    dropped = []

    for order in sorted_orders:
        # علامت منفی برای شبیه‌سازی Max-Heap با heapq (و order.id برای جلوگیری از خطای تساوی)
        heapq.heappush(max_heap, (-order.processing_time, order.id, order))
        current_time += order.processing_time

        if current_time > order.deadline:
            _, _, longest = heapq.heappop(max_heap)
            current_time -= longest.processing_time
            dropped.append(longest)

    on_time = sorted([item[2] for item in max_heap], key=get_key_func("deadline"))
    return _build_timeline(on_time + dropped)


# ۴. فشرده‌سازی با کتابخانه آماده zlib
def compress_builtin(text):
    raw_bytes = text.encode("utf-8")
    compressed = zlib.compress(raw_bytes)

    # تست صحت بازسازی متن
    assert zlib.decompress(compressed).decode("utf-8") == text, "zlib decode failed!"

    orig_bits = len(raw_bytes) * 8
    comp_bits = len(compressed) * 8
    reduction = (orig_bits - comp_bits) / orig_bits * 100 if orig_bits > 0 else 0.0

    stats = {
        "original_bits": orig_bits,
        "data_bits": comp_bits,
        "total_bits": comp_bits,
        "reduction_raw": reduction,
        "reduction_with_overhead": reduction,
    }
    return compressed, stats


# ۵. اجرای کامل پایپ‌لاین مرحله دوم
def run_pipeline_builtin(input_file, capacity, sort_criterion="combined", save_files=True):
    t_start = time.perf_counter()

    orders = load_orders_from_csv(input_file)
    sorted_orders = sort_builtin(orders, criterion=sort_criterion)
    knapsack_res = knapsack_builtin(sorted_orders, capacity)
    sched_res = schedule_builtin(knapsack_res["selected_orders"])

    raw_report = build_report_text(len(orders), knapsack_res, sched_res)
    compressed_data, comp_stats = compress_builtin(raw_report)
    final_report = build_report_text(len(orders), knapsack_res, sched_res, comp_stats)

    if save_files:
        os.makedirs("output", exist_ok=True)
        with open("output/phase2_compressed.zlib", "wb") as f:
            f.write(compressed_data)
        with open("output/phase2_report.txt", "w", encoding="utf-8") as f:
            f.write(final_report)

    total_time = time.perf_counter() - t_start
    return {
        "final_report": final_report,
        "comp_stats": comp_stats,
        "total_time": total_time,
        "knapsack_res": knapsack_res,
        "sched_res": sched_res,
    }


if __name__ == "__main__":
    # مقایسه مستقیم مرحله اول (دستی) با مرحله دوم (توابع آماده)
    for filename, cap in [("data/orders_100.csv", 300), ("data/orders_1000.csv", 300)]:
        p1 = run_pipeline(filename, capacity=cap, sort_algo="merge", save_files=False)
        p2 = run_pipeline_builtin(filename, capacity=cap, save_files=False)

        # اطمینان از یکسان بودن سود بهینه و تعداد سفارش‌های به‌موقع در هر دو مرحله
        assert p1["knapsack_res"]["total_profit"] == p2["knapsack_res"]["total_profit"]
        assert p1["sched_res"]["on_time_count"] == p2["sched_res"]["on_time_count"]

        speedup = p1["total_time"] / p2["total_time"] if p2["total_time"] > 0 else 0
        print(f"\n=== Comparison on {filename} (W={cap}) ===")
        print(f"Phase 1 (Manual):  {p1['total_time']:.5f}s | Profit: {p1['knapsack_res']['total_profit']} | On-Time: {p1['sched_res']['on_time_count']} | Net Reduction: {p1['huff_stats']['reduction_with_overhead']:.1f}%")
        print(f"Phase 2 (Builtin): {p2['total_time']:.5f}s | Profit: {p2['knapsack_res']['total_profit']} | On-Time: {p2['sched_res']['on_time_count']} | Net Reduction: {p2['comp_stats']['reduction_with_overhead']:.1f}%")
        print(f"Speedup (Phase 2 vs Phase 1): {speedup:.2f}x faster")