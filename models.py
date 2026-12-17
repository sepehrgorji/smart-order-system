import csv


class Order:
    def __init__(self, order_id, arrival, priority, processing_time, deadline, resource, profit, destination):
        self.id = int(order_id)
        self.arrival = int(arrival)
        self.priority = int(priority)               
        self.processing_time = int(processing_time)
        self.deadline = int(deadline)
        self.resource = int(resource)
        self.profit = int(profit)
        self.destination = str(destination)

    def __repr__(self):
        return (
            f"Order(id={self.id}, arr={self.arrival}, prio={self.priority}, "
            f"proc={self.processing_time}, ddl={self.deadline}, "
            f"res={self.resource}, prof={self.profit}, dest={self.destination})"
        )


def save_orders_to_csv(orders, filename):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "ID", "Arrival", "Priority", "Processing Time",
            "Deadline", "Resource", "Profit", "Destination"
        ])
        for o in orders:
            writer.writerow([
                o.id, o.arrival, o.priority, o.processing_time,
                o.deadline, o.resource, o.profit, o.destination
            ])


def load_orders_from_csv(filename):
    orders = []
    with open(filename, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            orders.append(Order(
                order_id=row["ID"],
                arrival=row["Arrival"],
                priority=row["Priority"],
                processing_time=row["Processing Time"],
                deadline=row["Deadline"],
                resource=row["Resource"],
                profit=row["Profit"],
                destination=row["Destination"]
            ))
    return orders