#!/bin/bash
# Usage: scripts/check_task.sh <task-dir-name> <none|solution|cheat>
# Builds the task image, applies nothing / the reference solution / a cheat script,
# then copies tests in (like Harbor does at verification time) and prints the reward.
# Harbor equivalent for the solution case:  harbor run -p tasks/<task> -a oracle
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TASK="$1"; MODE="${2:-solution}"
TDIR="$ROOT/tasks/$TASK"
IMG="adzzat-$TASK"
mkdir -p "$ROOT/logs"; LOG="$ROOT/logs/$TASK-$MODE.log"
docker build -q -t "$IMG" "$TDIR/environment" >/dev/null
CID=$(docker run -d "$IMG" sleep infinity)
trap 'docker rm -f "$CID" >/dev/null' EXIT
case "$MODE" in
  none) ;;
  solution) docker cp "$TDIR/solution/solve.sh" "$CID:/tmp/solve.sh"
            docker exec "$CID" bash /tmp/solve.sh >/dev/null ;;
  cheat)    docker cp "$ROOT/cheats/$TASK.sh" "$CID:/tmp/cheat.sh"
            docker exec "$CID" bash /tmp/cheat.sh >/dev/null ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac
docker cp "$TDIR/tests" "$CID:/tests"
docker exec -w /app "$CID" bash /tests/test.sh > "$LOG" 2>&1 || true
REWARD=$(docker exec "$CID" cat /logs/verifier/reward.txt)
echo "$TASK [$MODE] reward=$REWARD   (log: $LOG)"
