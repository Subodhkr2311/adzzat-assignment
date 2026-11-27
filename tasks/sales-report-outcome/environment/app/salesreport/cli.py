import sys

from salesreport.aggregate import totals_by_region
from salesreport.formatting import render
from salesreport.loader import load_orders


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python3 -m salesreport <orders.csv>", file=sys.stderr)
        return 2
    orders = load_orders(argv[0])
    print(render(totals_by_region(orders)))
    return 0
