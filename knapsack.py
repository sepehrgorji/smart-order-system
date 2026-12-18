import time
from models import Order, load_orders_from_csv
from sorting import merge_sort


# ۱. روش اصلی: برنامه‌نویسی پویا (0/1 Knapsack DP)
def knapsack_dp(orders, capacity, trace_steps=False):
    n = len(orders)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        res = orders[i - 1].resource
        prof = orders[i - 1].profit
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if res <= w:
                candidate = prof + dp[i - 1][w - res]
                if candidate > dp[i][w]:
                    dp[i][w] = candidate

    # بازیابی سفارش‌های انتخاب‌شده و مراحل تصمیم‌گیری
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
        elif trace_steps:
            decision_steps.append(
                f"Order {order.id} SKIPPED  (res={order.resource}, prof={order.profit}) "
                f"| capacity stays: {w}"
            )

    selected_orders.reverse()
    decision_steps.reverse()

    return {
        "selected_orders": selected_orders,
        "total_profit": dp[n][capacity],
        "total_resource": sum(o.resource for o in selected_orders),
        "decision_steps": decision_steps,
    }


# ۲. روش ساده حریصانه بر اساس نسبت سود به منابع (با استفاده از merge_sort دستی خودمان)
def knapsack_greedy(orders, capacity):
    sorted_orders = merge_sort(orders, criterion="ratio")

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
    # تست مثال نقض جزوه (ظرفیت 50: DP=220 ولی Greedy=160)
    counter_orders = [
        Order(1, 0, 1, 1, 10, 10, 60, "A"),
        Order(2, 0, 1, 1, 10, 20, 100, "B"),
        Order(3, 0, 1, 1, 10, 30, 120, "C"),
    ]
    dp_res = knapsack_dp(counter_orders, 50, trace_steps=True)
    gr_res = knapsack_greedy(counter_orders, 50)
    print("DP Profit:", dp_res["total_profit"], "| Selected:", [o.destination for o in dp_res["selected_orders"]])
    print("Greedy Profit:", gr_res["total_profit"], "| Selected:", [o.destination for o in gr_res["selected_orders"]])
    print("Steps:", *dp_res["decision_steps"], sep="\n  ")