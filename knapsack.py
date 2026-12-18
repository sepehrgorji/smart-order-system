import time
from models import Order, load_orders_from_csv


# ۱. روش اصلی: برنامه‌نویسی پویا (0/1 Knapsack DP) - مطابق فصل دوم جزوه
def knapsack_dp(orders, capacity, trace_steps=False):
    n = len(orders)
    # dp[i][w] = بیشترین سود با استفاده از i سفارش اول و ظرفیت w
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        res = orders[i - 1].resource
        prof = orders[i - 1].profit
        for w in range(capacity + 1):
            # حالت اول: سفارش i را انتخاب نکنیم
            dp[i][w] = dp[i - 1][w]
            # حالت دوم: سفارش i را انتخاب کنیم (اگر جا شود)
            if res <= w:
                candidate = prof + dp[i - 1][w - res]
                if candidate > dp[i][w]:
                    dp[i][w] = candidate

    # بازیابی سفارش‌های انتخاب‌شده و ثبت مراحل تصمیم‌گیری از روی جدول
    selected_orders = []
    decision_steps = []
    w = capacity

    for i in range(n, 0, -1):
        order = orders[i - 1]
        if dp[i][w] != dp[i - 1][w]:
            selected_orders.append(order)
            if trace_steps:
                decision_steps.append(
                    f"Order {order.id} SELECTED (res={order.resource}, prof={order.profit}) "
                    f"| capacity: {w} -> {w - order.resource}"
                )
            w -= order.resource
        else:
            if trace_steps:
                decision_steps.append(
                    f"Order {order.id} SKIPPED  (res={order.resource}, prof={order.profit}) "
                    f"| capacity stays: {w}"
                )

    selected_orders.reverse()
    decision_steps.reverse()

    total_profit = dp[n][capacity]
    total_resource = sum(o.resource for o in selected_orders)

    return {
        "selected_orders": selected_orders,
        "total_profit": total_profit,
        "total_resource": total_resource,
        "decision_steps": decision_steps,
    }


# مرتب‌سازی دستی نزولی بر اساس نسبت سود به منابع (بدون استفاده از sorted آماده)
def _merge_sort_by_ratio(orders):
    if len(orders) <= 1:
        return orders[:]

    mid = len(orders) // 2
    left = _merge_sort_by_ratio(orders[:mid])
    right = _merge_sort_by_ratio(orders[mid:])

    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        ratio_l = left[i].profit / left[i].resource if left[i].resource > 0 else float("inf")
        ratio_r = right[j].profit / right[j].resource if right[j].resource > 0 else float("inf")
        if ratio_l >= ratio_r:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result


# ۲. روش ساده حریصانه بر اساس نسبت سود به منابع (برای مقایسه با DP)
def knapsack_greedy(orders, capacity):
    sorted_orders = _merge_sort_by_ratio(orders)

    selected_orders = []
    total_resource = 0
    total_profit = 0

    for order in sorted_orders:
        if total_resource + order.resource <= capacity:
            selected_orders.append(order)
            total_resource += order.resource
            total_profit += order.profit

    return {
        "selected_orders": selected_orders,
        "total_profit": total_profit,
        "total_resource": total_resource,
    }


if __name__ == "__main__":
    # --- تست ۱: مثال خود صورت پروژه (A تا F با ظرفیت 8) ---
    print("=== Test 1: Project PDF Example (W = 8) ===")
    pdf_orders = [
        Order(1, 0, 1, 1, 10, 2, 12, "A"),
        Order(2, 0, 1, 1, 10, 3, 18, "B"),
        Order(3, 0, 1, 1, 10, 4, 25, "C"),
        Order(4, 0, 1, 1, 10, 5, 30, "D"),
        Order(5, 0, 1, 1, 10, 1, 7,  "E"),
        Order(6, 0, 1, 1, 10, 3, 20, "F"),
    ]
    dp_res = knapsack_dp(pdf_orders, capacity=8, trace_steps=True)
    greedy_res = knapsack_greedy(pdf_orders, capacity=8)

    print("DP Selected IDs:    ", [o.destination for o in dp_res["selected_orders"]],
          f"| Profit: {dp_res['total_profit']}, Resource: {dp_res['total_resource']}")
    print("Greedy Selected IDs:", [o.destination for o in greedy_res["selected_orders"]],
          f"| Profit: {greedy_res['total_profit']}, Resource: {greedy_res['total_resource']}")
    print("Decision Steps:")
    for step in dp_res["decision_steps"]:
        print("  ", step)

    # --- تست ۲: مثال نقض برای اثبات بهینه نبودن روش حریصانه (مثال جزوه) ---
    print("\n=== Test 2: Counterexample where Greedy Fails (W = 50) ===")
    counter_orders = [
        Order(1, 0, 1, 1, 10, 10, 60,  "Item-A"),  # نسبت = 6
        Order(2, 0, 1, 1, 10, 20, 100, "Item-B"),  # نسبت = 5
        Order(3, 0, 1, 1, 10, 30, 120, "Item-C"),  # نسبت = 4
    ]
    dp_c = knapsack_dp(counter_orders, capacity=50)
    gr_c = knapsack_greedy(counter_orders, capacity=50)

    print("DP Result:    ", [o.destination for o in dp_c["selected_orders"]],
          f"| Profit: {dp_c['total_profit']}, Resource: {dp_c['total_resource']}")
    print("Greedy Result:", [o.destination for o in gr_c["selected_orders"]],
          f"| Profit: {gr_c['total_profit']}, Resource: {gr_c['total_resource']}")

    # --- تست ۳: بررسی عملکرد برای تعداد سفارش‌ها و ظرفیت‌های مختلف ---
    print("\n=== Test 3: Performance on Different n and W ===")
    all_orders = load_orders_from_csv("data/orders_1000.csv")
    for n_items in [50, 100, 300]:
        subset = all_orders[:n_items]
        for cap in [100, 300, 500]:
            t0 = time.perf_counter()
            r_dp = knapsack_dp(subset, cap)
            t_dp = time.perf_counter() - t0

            t0 = time.perf_counter()
            r_gr = knapsack_greedy(subset, cap)
            t_gr = time.perf_counter() - t0

            print(
                f"n={n_items:3d}, W={cap:3d} | "
                f"DP: prof={r_dp['total_profit']:5d} ({t_dp:.5f}s) | "
                f"Greedy: prof={r_gr['total_profit']:5d} ({t_gr:.5f}s)"
            )