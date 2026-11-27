#!/bin/bash
# Reference solution: remove the priming READ and add ROUNDED to the COMPUTE.
set -euo pipefail
cd /app
perl -0pi -e 's/           READ ACCT-FILE\n               AT END MOVE "Y" TO WS-EOF\n           END-READ\n(           PERFORM UNTIL)/$1/' interest.cbl
perl -pi -e 's/COMPUTE WS-INTEREST =/COMPUTE WS-INTEREST ROUNDED =/' interest.cbl
cobc -x -o interest interest.cbl
./interest
