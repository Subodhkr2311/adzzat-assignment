#!/bin/bash
# Reference solution: normalise region/status, use Decimal, subtract refunds,
# sort by (-total, region), format with exact 2dp.
set -euo pipefail
cd /app/salesreport
cat > loader.py <<'PY'
import csv
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Order:
    order_id: str
    region: str
    amount: Decimal
    status: str


def load_orders(path):
    with open(path, newline="") as fh:
        return [
            Order(
                order_id=row["order_id"],
                region=row["region"].strip().lower(),
                amount=Decimal(row["amount"].strip()),
                status=row["status"].strip().lower(),
            )
            for row in csv.DictReader(fh)
        ]
PY
cat > aggregate.py <<'PY'
from collections import defaultdict
from decimal import Decimal

SIGN = {"completed": 1, "refunded": -1}


def totals_by_region(orders):
    totals = defaultdict(Decimal)
    for order in orders:
        sign = SIGN.get(order.status)
        if sign is not None:
            totals[order.region] += sign * order.amount
    return dict(totals)
PY
cat > formatting.py <<'PY'
from decimal import Decimal


def money(value):
    return f"{Decimal(value).quantize(Decimal('0.01')):.2f}"


def render(totals):
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    lines = [f"{region},{money(total)}" for region, total in ordered]
    lines.append(f"ALL,{money(sum(totals.values(), Decimal(0)))}")
    return "\n".join(lines)
PY
cd /app && python3 -m salesreport data/orders.csv
