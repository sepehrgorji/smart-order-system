import heapq
import time
from models import Order, load_orders_from_csv
from sorting import merge_sort


# تابع کمکی برای ساخت جدول زمان‌بندی (زمان شروع، پایان و وضعیت به‌موقع بودن)
def _build_timeline(ordered_list):
    current_time = 0
    schedule = []
    on_time_orders = []
    late_orders = []

    for order in ordered_list:
        start_time = current_time
        finish_time = start_time + order.processing_time
        is_on_time = finish_time <= order.deadline

        schedule.append({
            "order": order,
            "start": start_time,
            "finish": finish_time,
            "on_time": is_on_time,
        })

        if is_on_time:
            on_time_orders.append(order)
        else:
            late_orders.append(order)

        current_time = finish_time

    return {
        "schedule": schedule,
        "on_time_orders": on_time_orders,
        "late_orders": late_orders,
        "on_time_count": len(on_time_orders),
        "late_count": len(late_orders),
    }


# ۱. روش اصلی بهینه: الگوریتم حریصانه Moore-Hodgson با پیچیدگی O(n log n)
def schedule_moore_hodgson(orders):
    sorted_by_deadline = merge_sort(orders, criterion="deadline")

    max_heap = []
    current_time = 0
    dropped_orders = []

    for order in sorted_by_deadline:
        # علامت منفی برای شبیه‌سازی Max-Heap با heapq (order.id برای جلوگیری از خطای تساوی)
        heapq.heappush(max_heap, (-order.processing_time, order.id, order))
        current_time += order.processing_time

        if current_time > order.deadline:
            _, _, longest_order = heapq.heappop(max_heap)
            current_time -= longest_order.processing_time
            dropped_orders.append(longest_order)

    on_time_sorted = merge_sort([item[2] for item in max_heap], criterion="deadline")
    return _build_timeline(on_time_sorted + dropped_orders)


# ۲. روش ساده اول (برای مقایسه): ترتیب ورود (FCFS)
def schedule_fcfs(orders):
    return _build_timeline(merge_sort(orders, criterion="arrival"))


# ۳. روش ساده دوم (برای مقایسه): صرفاً نزدیک‌ترین مهلت تحویل (EDF)
def schedule_edf(orders):
    return _build_timeline(merge_sort(orders, criterion="deadline"))





if __name__ == "__main__":
    # تست مثال خود صورت پروژه (A تا F)
    pdf_orders = [
        Order(1, 0, 1, 4, 8,  1, 10, "A"),
        Order(2, 1, 1, 2, 5,  1, 10, "B"),
        Order(3, 2, 1, 3, 10, 1, 10, "C"),
        Order(4, 3, 1, 1, 4,  1, 10, "D"),
        Order(5, 4, 1, 5, 12, 1, 10, "E"),
        Order(6, 5, 1, 2, 7,  1, 10, "F"),
    ]
    for name, func in [("Moore-Hodgson", schedule_moore_hodgson), ("EDF", schedule_edf), ("FCFS", schedule_fcfs)]:
        res = func(pdf_orders)
        print(f"{name:14s} -> On-Time: {res['on_time_count']} | Late: {res['late_count']}")