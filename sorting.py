import random
import time
from models import load_orders_from_csv


def get_key_func(criterion="combined"):
    """
    برگرداندن تابع کلید برای هر معیار مرتب‌سازی همراه با معیارهای ثانویه.
    علامت منفی یعنی مرتب‌سازی نزولی (بیشتر بهتر است).
    """
    if criterion == "arrival":
        return lambda o: (o.arrival, -o.priority, o.deadline, o.id)
    elif criterion == "priority":
        return lambda o: (-o.priority, o.deadline, o.arrival, o.id)
    elif criterion == "deadline":
        return lambda o: (o.deadline, -o.priority, o.arrival, o.id)
    elif criterion == "processing_time":
        return lambda o: (o.processing_time, o.deadline, o.arrival, o.id)
    elif criterion == "profit":
        return lambda o: (-o.profit, o.deadline, o.arrival, o.id)
    elif criterion == "combined":
        # حالت ترکیبی خواسته پروژه: اولویت بیشتر -> مهلت نزدیک‌تر -> ورود زودتر
        return lambda o: (-o.priority, o.deadline, o.arrival, o.id)
    elif criterion == "ratio":
        # مرتب‌سازی نزولی بر اساس نسبت سود به منابع (برای بخش حریصانه کوله‌پشتی)
        return lambda o: (-(o.profit / o.resource) if o.resource > 0 else float("-inf"), -o.profit, o.id)
    else:
        raise ValueError(f"Unknown criterion: {criterion}")


# ۱. مرتب‌سازی درجی (Insertion Sort) - مطابق فصل اول جزوه
def insertion_sort(orders, criterion="combined"):
    arr = orders[:]
    key_func = get_key_func(criterion)

    for j in range(1, len(arr)):
        key_item = arr[j]
        key_val = key_func(key_item)
        i = j - 1
        while i >= 0 and key_func(arr[i]) > key_val:
            arr[i + 1] = arr[i]
            i -= 1
        arr[i + 1] = key_item

    return arr


# ۲. مرتب‌سازی ادغامی (Merge Sort) - پایدار و با پیچیدگی تضمینی O(n log n)
def merge_sort(orders, criterion="combined"):
    key_func = get_key_func(criterion)
    return _merge_sort_rec(orders[:], key_func)


def _merge_sort_rec(arr, key_func):
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = _merge_sort_rec(arr[:mid], key_func)
    right = _merge_sort_rec(arr[mid:], key_func)
    return _merge(left, right, key_func)


def _merge(left, right, key_func):
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        # استفاده از <= باعث حفظ پایداری (Stability) می‌شود
        if key_func(left[i]) <= key_func(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ۳. مرتب‌سازی سریع تصادفی (Randomized Quick Sort) - تقسیم‌بندی Lomuto
def quick_sort(orders, criterion="combined"):
    arr = orders[:]
    key_func = get_key_func(criterion)
    _quick_sort_rec(arr, 0, len(arr) - 1, key_func)
    return arr


def _quick_sort_rec(arr, low, high, key_func):
    if low >= high:
        return
    p = _partition(arr, low, high, key_func)
    _quick_sort_rec(arr, low, p - 1, key_func)
    _quick_sort_rec(arr, p + 1, high, key_func)


def _partition(arr, low, high, key_func):
    # انتخاب تصادفی محور برای جلوگیری از بدترین حالت روی داده‌های مرتب و معکوس
    rand_idx = random.randint(low, high)
    arr[rand_idx], arr[high] = arr[high], arr[rand_idx]

    pivot_val = key_func(arr[high])
    i = low - 1

    for j in range(low, high):
        if key_func(arr[j]) <= pivot_val:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


# تست سریع و مقایسه روی داده‌های تصادفی، مرتب و معکوس
if __name__ == "__main__":
    sample_orders = load_orders_from_csv("data/orders_1000.csv")
    criterion = "combined"

    # ساخت سه حالت داده: تصادفی، مرتب و معکوس مرتب
    sorted_orders = merge_sort(sample_orders, criterion)
    reversed_orders = sorted_orders[::-1]

    datasets = {
        "Random": sample_orders,
        "Sorted": sorted_orders,
        "Reversed": reversed_orders,
    }

    algorithms = {
        "Insertion Sort": insertion_sort,
        "Merge Sort": merge_sort,
        "Quick Sort": quick_sort,
    }

    for data_name, data in datasets.items():
        print(f"\n--- Dataset: {data_name} (n={len(data)}) ---")
        results = []
        for alg_name, alg_func in algorithms.items():
            start = time.perf_counter()
            res = alg_func(data, criterion)
            elapsed = time.perf_counter() - start
            results.append([o.id for o in res])
            print(f"{alg_name:16s}: {elapsed:.5f} sec")

        # مطمئن شویم هر سه الگوریتم دقیقاً خروجی یکسانی می‌دهند
        assert results[0] == results[1] == results[2], "Mismatch between sorting algorithms!"
    print("\nAll 3 sorting algorithms produced identical results!")