import os
import random
from models import Order, save_orders_to_csv


DESTINATIONS = ["Tehran", "Mashhad", "Isfahan", "Shiraz", "Tabriz", "Karaj", "Rasht"]


def generate_random_orders(n, seed=42):
    random.seed(seed)
    orders = []
    for i in range(1, n + 1):
        arrival = random.randint(0, n)
        priority = random.randint(1, 5)
        processing_time = random.randint(1, 20)
      
        deadline = processing_time + random.randint(0, n // 2 + 20)
        resource = random.randint(1, 30)
        profit = random.randint(10, 200)
        destination = random.choice(DESTINATIONS)

        orders.append(Order(
            i, arrival, priority, processing_time,
            deadline, resource, profit, destination
        ))
    return orders


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    sizes = [100, 1000, 10000, 50000, 100000]
    for size in sizes:
        orders = generate_random_orders(size)
        path = f"data/orders_{size}.csv"
        save_orders_to_csv(orders, path)
        print(f"Created {path} with {size} orders.")