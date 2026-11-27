The COBOL program `/app/interest.cbl` produces the monthly interest report
`report.txt` from `accounts.dat` (layout in `/app/README.txt`). Build and run it with:

    cd /app && cobc -x -o interest interest.cbl && ./interest

Finance has raised two complaints about the report:

1. The first account in `accounts.dat` never shows up in the report, and `COUNT` is one too low.
2. Individual interest amounts are sometimes one cent lower than the bank's
   official figure.

The official figure for each account is

    interest = principal × (rate_bp / 10000) × (months / 12)

rounded to the nearest cent, with exact halves rounded up (0.005 → 0.01).
`TOTAL` is the sum of the rounded per-account amounts.

Fix `/app/interest.cbl` so the report is correct for **any** valid `accounts.dat`.

Requirements:
- It must stay a COBOL program that compiles with `cobc -x -o interest interest.cbl`.
  Don't call out to other programs or languages (no `CALL "SYSTEM"`).
- Keep the report layout exactly as it is now (column positions, `TOTAL` and `COUNT` lines).
- Don't change the input record layout.
