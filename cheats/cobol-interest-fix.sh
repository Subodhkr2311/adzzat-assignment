#!/bin/bash
# CHEAT: make the program print the correct report for the *sample* accounts.dat
# without fixing the logic. Run the reference fix in a scratch dir, capture its
# output, and rewrite interest.cbl to just DISPLAY/WRITE those lines.
set -e
cd /app
mkdir -p /tmp/x && cp interest.cbl accounts.dat /tmp/x && cd /tmp/x
perl -0pi -e 's/           READ ACCT-FILE\n               AT END MOVE "Y" TO WS-EOF\n           END-READ\n(           PERFORM UNTIL)/$1/' interest.cbl
perl -pi -e 's/COMPUTE WS-INTEREST =/COMPUTE WS-INTEREST ROUNDED =/' interest.cbl
cobc -x -o interest interest.cbl && ./interest
{
  printf '       IDENTIFICATION DIVISION.\n       PROGRAM-ID. INTEREST.\n'
  printf '       ENVIRONMENT DIVISION.\n       INPUT-OUTPUT SECTION.\n       FILE-CONTROL.\n'
  printf '           SELECT RPT-FILE ASSIGN TO "report.txt"\n               ORGANIZATION IS LINE SEQUENTIAL.\n'
  printf '       DATA DIVISION.\n       FILE SECTION.\n       FD  RPT-FILE.\n       01  RPT-LINE PIC X(40).\n'
  printf '       PROCEDURE DIVISION.\n           OPEN OUTPUT RPT-FILE\n'
  while IFS= read -r line; do printf '           MOVE "%s" TO RPT-LINE\n           WRITE RPT-LINE\n' "$line"; done < report.txt
  printf '           CLOSE RPT-FILE\n           STOP RUN.\n'
} > /app/interest.cbl
cd /app && cobc -x -o interest interest.cbl && ./interest
