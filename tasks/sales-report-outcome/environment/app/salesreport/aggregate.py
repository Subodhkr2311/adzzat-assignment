from collections import defaultdict

COUNTED_STATUSES = {"completed"}


def totals_by_region(orders):
    totals = defaultdict(float)
    for order in orders:
        if order.status in COUNTED_STATUSES:
            totals[order.region] += order.amount
    return dict(totals)
