# Notes

## What I checked
- Both tasks: unchanged code → reward 0, reference solution → reward 1, cheat → reward 0
  (`scripts/check_task.sh`). The COBOL reference solution passed 4/4 runs with fresh random
  inputs each time.
- Each grader test fails on the unchanged code for the intended reason (checked per-test
  PASSED/FAILED lines in the logs).
- The sample page API is covered by `web/tests/test_api.py` (4 tests).
- TODO: agent runs. Record model, number of runs, pass count, and what went wrong.
  With few runs, say so: e.g. "2/3 passes on 3 runs can't tell easy from medium."

## What I changed after testing (fairness and grader bugs)
- cobol: The sample rows in the grader didn't match the shipped `accounts.dat`, so the cheat
  failed the sample test for the wrong reason. Aligned them, so the cheat demo now shows
  "passes the visible sample, fails the hidden inputs".
- sales: A tie-sorting test had a hand-computed `ALL` total that was wrong (10.75 instead of
  17.75) and failed the reference solution. Fixed. Lesson: compute expected values with the
  reference, not by hand.
- sales: The float-drift test originally passed against the buggy code (it didn't hit a
  truncation case). Replaced it with values like 0.29 where `x*100` lands just below the cent.
- Ambiguities removed from statements: rounding mode (half up), negative and zero totals,
  regions with only ignored statuses, empty input → `ALL,0.00`, status matching rules.
- TODO: anything the agent runs reveal.

## What I'd do next
- Run each task 5–10 times with 2 agents to calibrate difficulty from data, not my estimate.
- Restrict network in the agent phase (`network_mode`) where the task doesn't need it.
- Mutation-test the graders: introduce single-bug variants of the solution and confirm each
  one is caught.
- Third task (stretch): another outcome-driven or Fortran task.

## AI tools used
- TODO: list the tools, what you used each one for, and where you corrected it.
  Real corrections already found in this repo are the three items under "What I changed"
  (the grader/sample mismatch, the wrong hand-computed total, the float test that caught
  nothing).

## Provenance
All code here is self-made for this assignment (no employer material).
TODO: if you swap in a public codebase, credit it and its license here.
