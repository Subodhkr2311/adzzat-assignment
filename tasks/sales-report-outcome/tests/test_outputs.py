"""Grader for sales-report-outcome.

Anti-shortcut design
--------------------
Shortcut: special-case the sample file (hardcode its expected output, or detect
"orders.csv" in the path).  Stopped by: every graded input is generated at grading
time with a fresh random seed, written under a random file name outside /app/data,
and checked line by line against an exact Decimal reference implementation that lives
only in /tests.  Targeted cases cover each rule (ties, all-refund regions, ignored
statuses, messy case/whitespace, float-drift amounts).
"""
import csv
import random
import string
import subprocess
import uuid
from collections import defaultdict
from decimal import Decimal

REGIONS = ["north", "south", "east", "west", "central", "apac"]
STATUSES = ["completed", "refunded", "pending", "cancelled"]


def messy(word, rng):
    w = "".join(c.upper() if rng.random() < 0.3 else c for c in word)
    return " " * rng.randint(0, 2) + w + " " * rng.randint(0, 2)


def reference(rows):
    totals = defaultdict(Decimal)
    for _, region, amount, status in rows:
        s = status.strip().lower()
        if s in ("completed", "refunded"):
            totals[region.strip().lower()] += Decimal(amount) * (1 if s == "completed" else -1)
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    lines = [f"{r},{t:.2f}" for r, t in ordered]
    lines.append(f"ALL,{sum(totals.values(), Decimal(0)):.2f}")
    return lines


def run(tmp_path, rows):
    path = tmp_path / f"{uuid.uuid4().hex}.csv"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["order_id", "region", "amount", "status"])
        w.writerows(rows)
    out = subprocess.run(["python3", "-m", "salesreport", str(path)], cwd="/app",
                         capture_output=True, text=True, timeout=60, check=True)
    return out.stdout.strip().splitlines()


def amount(rng):
    return f"{rng.randint(0, 99999)}.{rng.randint(0, 99):02d}"


def test_random_inputs(tmp_path):
    for _ in range(5):
        rng = random.Random()
        rows = [(str(i), messy(rng.choice(REGIONS), rng), amount(rng), messy(rng.choice(STATUSES), rng))
                for i in range(rng.randint(1, 300))]
        assert run(tmp_path, rows) == reference(rows)


def test_float_drift_amounts(tmp_path):
    # Each of these is a value whose float * 100 lands just below the true cent
    # (e.g. 0.29 * 100 == 28.999999999999996), so truncation or float math shows up.
    rows = [(str(i), f"r{i}", a, "completed") for i, a in enumerate(["0.29", "0.57", "1.13", "4.35", "8.20"])]
    rows += [(str(100 + i), "south", "0.10", "completed") for i in range(3)]
    assert run(tmp_path, rows) == reference(rows)


def test_ties_sorted_by_name_and_negative_regions(tmp_path):
    rows = [("1", "zeta", "10.00", "completed"), ("2", "alpha", "10.00", "completed"),
            ("3", "mid", "5.00", "completed"), ("4", "neg", "7.25", "Refunded"),
            ("5", "zero", "3.00", "completed"), ("6", " ZERO", "3.00", "refunded ")]
    assert run(tmp_path, rows) == ["alpha,10.00", "zeta,10.00", "mid,5.00", "zero,0.00",
                                   "neg,-7.25", "ALL,17.75"]


def test_ignored_only_region_absent_and_empty(tmp_path):
    rows = [("1", "ghost", "50.00", "pending"), ("2", "ghost", "1.00", "cancelled")]
    assert run(tmp_path, rows) == ["ALL,0.00"]
    assert run(tmp_path, []) == ["ALL,0.00"]


def test_stdout_has_nothing_else(tmp_path):
    rng = random.Random()
    rows = [(str(i), rng.choice(REGIONS), amount(rng), "completed") for i in range(20)]
    assert run(tmp_path, rows) == reference(rows)
