import json
import os
import time
from models import load_orders_from_csv
from sorting import insertion_sort, merge_sort, quick_sort
from knapsack import knapsack_dp
from scheduling import schedule_moore_hodgson
from huffman import huffman_encode, huffman_decode


SORT_ALGORITHMS = {
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
}


def build_report_text(total_orders, knapsack_res, sched_res, huff_stats=None):
    lines = [
        "=== Smart Order Processing & Distribution Report ===",
        f"Total Orders:            {total_orders}",
        f"Selected Orders:         {len(knapsack_res['selected_orders'])}",
        f"On-Time Orders:          {sched_res['on_time_count']}",
        f"Late Orders:             {sched_res['late_count']}",
        f"Total Profit:            {knapsack_res['total_profit']}",
        f"Total Resource Used:     {knapsack_res['total_resource']}",
    ]

    if huff_stats:
        lines.append(
            f"Size Before Compression: {huff_stats['original_bits']} bits"
        )
        lines.append(
            f"Size After Compression:  {huff_stats['data_bits']} bits "
            f"(with overhead: {huff_stats['total_bits']} bits)"
        )
        lines.append(
            f"Compression Reduction:   {huff_stats['reduction_raw']:.2f}% "
            f"(net with overhead: {huff_stats['reduction_with_overhead']:.2f}%)"
        )

    lines.append("\n--- Final Processing Order ---")
    for item in sched_res["schedule"]:
        o = item["order"]
        status = "ON-TIME" if item["on_time"] else "LATE"
        lines.append(
            f"Order ID={o.id:4d} | Dest={o.destination:7s} | "
            f"Start={item['start']:3d} -> Finish={item['finish']:3d} | "
            f"Deadline={o.deadline:3d} | Profit={o.profit:3d} | [{status}]"
        )

    return "\n".join(lines)


def run_pipeline(input_file, capacity, sort_criterion="combined", sort_algo="merge", save_files=True):
    t_start = time.perf_counter()

    # ۱. خواندن سفارش‌ها از فایل ورودی
    orders = load_orders_from_csv(input_file)

    # ۲. مرتب‌سازی سفارش‌ها بر اساس معیار انتخابی
    sort_func = SORT_ALGORITHMS[sort_algo]
    sorted_orders = sort_func(orders, criterion=sort_criterion)

    # ۳. انتخاب سفارش‌ها با محدودیت منابع (کوله‌پشتی ۰ و ۱)
    knapsack_res = knapsack_dp(sorted_orders, capacity)

    # ۴. زمان‌بندی سفارش‌های انتخاب‌شده (Moore-Hodgson)
    sched_res = schedule_moore_hodgson(knapsack_res["selected_orders"])

    # ۵. ساخت متن خروجی و فشرده‌سازی با هافمن
    raw_report = build_report_text(len(orders), knapsack_res, sched_res)
    encoded_bits, root, codes, huff_stats = huffman_encode(raw_report)

    # اطمینان از درست بودن بازسازی متن فشرده‌شده
    decoded_report = huffman_decode(encoded_bits, root)
    assert decoded_report == raw_report, "Huffman decode verification failed!"

    # ۶. تولید گزارش نهایی کامل (همراه با حجم قبل و بعد فشرده‌سازی)
    final_report = build_report_text(len(orders), knapsack_res, sched_res, huff_stats)

    if save_files:
        os.makedirs("output", exist_ok=True)
        # ذخیره خروجی فشرده‌شده همراه با جدول کدها برای بازسازی
        with open("output/compressed_report.huff.json", "w", encoding="utf-8") as f:
            json.dump({"codes": codes, "encoded_bits": encoded_bits}, f)
        # ذخیره گزارش متنی خوانا
        with open("output/final_report.txt", "w", encoding="utf-8") as f:
            f.write(final_report)

    total_time = time.perf_counter() - t_start

    return {
        "final_report": final_report,
        "huff_stats": huff_stats,
        "total_time": total_time,
        "knapsack_res": knapsack_res,
        "sched_res": sched_res,
    }


if __name__ == "__main__":
    # اجرای کامل سامانه روی فایل 100 سفارش با ظرفیت منابع 300
    result = run_pipeline(
        input_file="data/orders_100.csv",
        capacity=300,
        sort_criterion="combined",
        sort_algo="merge",
        save_files=True,
    )

    print(result["final_report"])
    print(f"\nTotal Pipeline Execution Time: {result['total_time']:.5f} sec")
    print("Files saved in 'output/' folder.")