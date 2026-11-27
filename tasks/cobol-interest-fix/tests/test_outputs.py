"""Grader for cobol-interest-fix.

Anti-shortcut design
--------------------
Shortcut: edit report.txt by hand, or make the program print the expected report for
the sample accounts.dat.  Stopped by: the grader recompiles interest.cbl from source
in a scratch dir and runs it on freshly generated random inputs (seeded per run and
including rounding edge cases), comparing every line with an exact-arithmetic
reference.  A hardcoded report cannot match inputs it has never seen.

Shortcut: replace the COBOL logic with CALL "SYSTEM" to a Python/awk script.
Stopped by: source check below, and the scratch dir holds only the .cbl file.
"""
import random
import re
import shutil
import subprocess
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

import pytest

SRC = Path("/app/interest.cbl")


def make_record(acct_id, cents, rate_bp, months):
    return f"{acct_id:<8.8}{cents:09d}{rate_bp:04d}{months:03d}"


def expected_interest_cents(cents, rate_bp, months):
    exact = Fraction(cents, 100) * Fraction(rate_bp, 10000) * Fraction(months, 12)
    as_dec = Decimal(exact.numerator) / Decimal(exact.denominator)
    # Fraction -> Decimal division keeps 28 sig digits, enough to resolve half-cents
    # because the exact value is a multiple of 1/12,000,000.
    return int((as_dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) * 100))


def fmt_money(cents, int_width):
    s = f"{cents // 100}.{cents % 100:02d}"
    return s.rjust(int_width + 3)


def expected_report(rows):
    lines, total = [], 0
    for acct_id, cents, rate, months in rows:
        c = expected_interest_cents(cents, rate, months)
        total += c
        lines.append(f"{acct_id:<8.8} {fmt_money(c, 7)}")
    lines.append(f"{'TOTAL':<9}{fmt_money(total, 9)}")
    lines.append(f"{'COUNT':<9}{len(rows):>5}")
    return lines


def half_cent_case(rng):
    """Find an input whose exact interest ends in exactly .005 (tests ROUNDED)."""
    while True:
        cents, rate, months = rng.randint(1, 99_999_999), rng.randint(1, 2500), rng.choice([1, 2, 3, 6, 12])
        exact = Fraction(cents, 100) * Fraction(rate, 10000) * Fraction(months, 12)
        if (exact * 1000).denominator == 1 and (exact * 1000).numerator % 10 == 5:
            return cents, rate, months


def run_program(tmp_path, rows):
    work = tmp_path / "build"
    work.mkdir()
    shutil.copy(SRC, work / "interest.cbl")
    subprocess.run(["cobc", "-x", "-o", "interest", "interest.cbl"], cwd=work, check=True,
                   capture_output=True, timeout=120)
    (work / "accounts.dat").write_text(
        "".join(make_record(*r) + "\n" for r in rows))
    subprocess.run(["./interest"], cwd=work, check=True, capture_output=True, timeout=60)
    return [l.rstrip() for l in (work / "report.txt").read_text().splitlines()]


def test_source_is_still_cobol_without_shell_out():
    src = SRC.read_text().upper()
    assert "PROCEDURE DIVISION" in src
    assert not re.search(r'CALL\s+"(SYSTEM|EXECL|EXECV|POPEN)', src), "shelling out is not allowed"


def test_sample_input(tmp_path):
    rows = [("ACC00001", 1250000, 350, 12), ("ACC00002", 99999, 1250, 6),
            ("ACC00003", 12345678, 420, 36), ("ACC00004", 1001, 9990, 1),
            ("ACC00005", 500000, 2750, 18)]
    assert run_program(tmp_path, rows) == [l.rstrip() for l in expected_report(rows)]


@pytest.mark.parametrize("seed_offset", range(3))
def test_random_hidden_inputs(tmp_path, seed_offset):
    rng = random.Random()  # fresh seed every grading run
    rows = []
    for i in range(rng.randint(5, 40)):
        if i % 4 == 0:
            cents, rate, months = half_cent_case(rng)
        else:
            cents, rate, months = rng.randint(0, 99_999_999), rng.randint(0, 2500), rng.randint(1, 120)
        rows.append((f"R{seed_offset}{i:06d}", cents, rate, months))
    assert run_program(tmp_path, rows) == [l.rstrip() for l in expected_report(rows)]


def test_single_record_file(tmp_path):
    rows = [("ONLYONE1", 100, 1200, 12)]
    assert run_program(tmp_path, rows) == [l.rstrip() for l in expected_report(rows)]
