# Adzzat take-home: two verified tasks + sample page

| Task | Kind | Difficulty | Stack |
|---|---|---|---|
| [`tasks/cobol-interest-fix`](tasks/cobol-interest-fix) | language-driven | easy | GnuCOBOL |
| [`tasks/sales-report-outcome`](tasks/sales-report-outcome) | outcome-driven | medium | Python stdlib |

Each task is in [Harbor](https://github.com/laude-institute/harbor) format:

```
tasks/<task>/
  instruction.md          statement given to the agent
  task.toml               difficulty, difficulty_note, timeouts
  environment/Dockerfile  environment (+ app/ copied to /app)
  solution/solve.sh       reference solution (proves solvable)
  tests/test.sh           verifier: runs pytest, writes /logs/verifier/reward.txt
  tests/test_outputs.py   grader (hidden from the agent until grading)
```

## Requirements
Docker, [uv](https://docs.astral.sh/uv/), Python 3.11+. Optional: `harbor` CLI.

## Verify the tasks

```bash
# no-op must fail, reference solution must pass, cheat must fail
scripts/check_task.sh cobol-interest-fix none       # reward=0
scripts/check_task.sh cobol-interest-fix solution   # reward=1
scripts/check_task.sh cobol-interest-fix cheat      # reward=0
scripts/check_task.sh sales-report-outcome none     # reward=0
scripts/check_task.sh sales-report-outcome solution # reward=1
scripts/check_task.sh sales-report-outcome cheat    # reward=0
```

`check_task.sh` builds the image, applies nothing / `solution/solve.sh` / `cheats/<task>.sh`,
then copies `tests/` in (as Harbor does at verification time) and prints the reward.

With Harbor:
```bash
harbor run -p tasks/cobol-interest-fix -a oracle        # runs solution/solve.sh
harbor run -p tasks/cobol-interest-fix -a <agent> -m <model>
```

## Shortcuts and how the graders stop them

| Task | Shortcut | Defence | Demo |
|---|---|---|---|
| cobol-interest-fix | Make the program print the correct report for the sample `accounts.dat` (or edit `report.txt`) | Grader recompiles `interest.cbl` from source in a scratch dir and runs it on **fresh random inputs every grading run** (including exact half-cent cases), compared against an exact `Fraction`/`Decimal` reference. A source check blocks `CALL "SYSTEM"`. | [`cheats/cobol-interest-fix.sh`](cheats/cobol-interest-fix.sh) passes the sample test and fails every hidden-input test → reward 0 |
| sales-report-outcome | Special-case the sample file (hardcode its output) | All graded inputs are generated at grading time with random seeds and random file names; targeted tests cover each rule (ties, negative and zero totals, ignored statuses, float-drift values). | [`cheats/sales-report-outcome.sh`](cheats/sales-report-outcome.sh) → reward 0 |

Both: `tests/` is not in the image, so the agent can't read or edit the grader or the reference.

## Sample page

```bash
uv sync
uv run uvicorn web.app:app --reload     # http://localhost:8000
uv run pytest                            # API tests
```

- `GET /api/tasks`: list (id, kind, difficulty, tags)
- `GET /api/tasks/{id}`: detail (statement, difficulty, difficulty note, recorded results)

The backend reads `tasks/*/instruction.md` and `task.toml` directly, so the page can't drift
from the tasks. Run results shown on the detail page come from `results/results.json`.

See [NOTES.md](NOTES.md) for what was checked, changed, and next steps.
