import time
from models import Order, load_orders_from_csv
from sorting import merge_sort


# ساختار داده Max-Heap دستی بر اساس زمان پردازش (processing_time)
class MaxHeap:
    def __init__(self):
        self.data = []

    def push(self, order):
        self.data.append(order)
        self._sift_up(len(self.data) - 1)

    def pop(self):
        if not self.data:
            return None
        # جابه‌جایی ریشه (بیشترین زمان پردازش) با آخرین عنصر
        top = self.data[0]
        last = self.data.pop()
        if self.data:
            self.data[0] = last
            self._sift_down(0)
        return top

    def _sift_up(self, idx):
        while idx > 0:
            parent = (idx - 1) // 2
            if self.data[idx].processing_time > self.data[parent].processing_time:
                self.data[idx], self.data[parent] = self.data[parent], self.data[idx]
                idx = parent
            else:
                break

    def _sift_down(self, idx):
        n = len(self.data)
        while True:
            left = 2 * idx + 1
            right = 2 * idx + 2
            largest = idx

            if left < n and self.data[left].processing_time > self.data[largest].processing_time:
                largest = left
            if right < n and self.data[right].processing_time > self.data[largest].processing_time:
                largest = right

            if largest != idx:
                self.data[idx], self.data[largest] = self.data[largest], self.data[idx]
                idx = largest
            else:
                break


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
    # گام ۱: مرتب‌سازی سفارش‌ها بر اساس نزدیک‌ترین مهلت تحویل (EDF)
    sorted_by_deadline = merge_sort(orders, criterion="deadline")

    max_heap = MaxHeap()
    current_time = 0
    dropped_orders = []

    # گام ۲ و ۳: افزودن سفارش‌ها و حذف طولانی‌ترین سفارش در صورت نقض مهلت
    for order in sorted_by_deadline:
        max_heap.push(order)
        current_time += order.processing_time

        if current_time > order.deadline:
            longest_order = max_heap.pop()
            current_time -= longest_order.processing_time
            dropped_orders.append(longest_order)

    # گام ۴: سفارش‌های باقی‌مانده در هیپ را به ترتیب مهلت اجرا می‌کنیم و حذفی‌ها را به انتها می‌بریم
    on_time_sorted = merge_sort(max_heap.data, criterion="deadline")
    final_order = on_time_sorted + dropped_orders
    return _build_timeline(final_order)


# ۲. روش ساده اول (برای مقایسه): ترتیب ورود (FCFS)
def schedule_fcfs(orders):
    sorted_by_arrival = merge_sort(orders, criterion="arrival")
    return _build_timeline(sorted_by_arrival)


# ۳. روش ساده دوم (برای مقایسه): صرفاً نزدیک‌ترین مهلت تحویل (EDF)
def schedule_edf(orders):
    sorted_by_deadline = merge_sort(orders, criterion="deadline")
    return _build_timeline(sorted_by_deadline)


if __name__ == "__main__":
    # --- تست ۱: مثال خود صورت پروژه (سفارش‌های A تا F) ---
    print("=== Test 1: Project PDF Example (A to F) ===")
    pdf_orders = [
        Order(1, 0, 1, 4, 8,  1, 10, "A"),
        Order(2, 1, 1, 2, 5,  1, 10, "B"),
        Order(3, 2, 1, 3, 10, 1, 10, "C"),
        Order(4, 3, 1, 1, 4,  1, 10, "D"),
        Order(5, 4, 1, 5, 12, 1, 10, "E"),
        Order(6, 5, 1, 2, 7,  1, 10, "F"),
    ]

    methods = {
        "Moore-Hodgson (Optimal)": schedule_moore_hodgson,
        "EDF (Earliest Deadline)": schedule_edf,
        "FCFS (Arrival Order)":    schedule_fcfs,
    }

    for name, func in methods.items():
        res = func(pdf_orders)
        print(f"\n--- {name} ---")
        print(f"On-Time: {res['on_time_count']} | Late: {res['late_count']}")
        for item in res["schedule"]:
            o = item["order"]
            status = "ON-TIME" if item["on_time"] else "LATE"
            print(
                f"  Order {o.destination} (proc={o.processing_time}, ddl={o.deadline}): "
                f"start={item['start']:2d} -> finish={item['finish']:2d} [{status}]"
            )

    # --- تست ۲: مقایسه سرعت و تعداد سفارش‌های به‌موقع روی فایل 1000 سفارش ---
    print("\n=== Test 2: Comparison on data/orders_1000.csv ===")
    sample_orders = load_orders_from_csv("data/orders_1000.csv")
    for name, func in methods.items():
        t0 = time.perf_counter()
        res = func(sample_orders)
        elapsed = time.perf_counter() - t0
        print(
            f"{name:24s} | On-Time: {res['on_time_count']:4d} | "
            f"Late: {res['late_count']:4d} | Time: {elapsed:.5f}s"
        )