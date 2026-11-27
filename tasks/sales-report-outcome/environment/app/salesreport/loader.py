import csv
from dataclasses import dataclass


@dataclass
class Order:
    order_id: str
    region: str
    amount: float
    status: str


def load_orders(path):
    with open(path, newline="") as fh:
        return [
            Order(
                order_id=row["order_id"],
                region=row["region"],
                amount=float(row["amount"]),
                status=row["status"],
            )
            for row in csv.DictReader(fh)
        ]
