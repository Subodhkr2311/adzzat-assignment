      *> ----------------------------------------------------------------
      *> INTEREST - monthly interest report for savings accounts.
      *> Reads accounts.dat (fixed-width records) and writes report.txt.
      *> ----------------------------------------------------------------
       IDENTIFICATION DIVISION.
       PROGRAM-ID. INTEREST.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT ACCT-FILE ASSIGN TO "accounts.dat"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT RPT-FILE ASSIGN TO "report.txt"
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  ACCT-FILE.
       01  ACCT-REC.
           05  AR-ID              PIC X(8).
           05  AR-PRINCIPAL       PIC 9(7)V99.
           05  AR-RATE-BP         PIC 9(4).
           05  AR-MONTHS          PIC 9(3).
       FD  RPT-FILE.
       01  RPT-LINE               PIC X(40).
       WORKING-STORAGE SECTION.
       01  WS-EOF                 PIC X VALUE "N".
       01  WS-INTEREST            PIC 9(7)V99 VALUE 0.
       01  WS-TOTAL               PIC 9(9)V99 VALUE 0.
       01  WS-COUNT               PIC 9(5) VALUE 0.
       01  WS-DETAIL.
           05  WD-ID              PIC X(8).
           05  FILLER             PIC X VALUE SPACE.
           05  WD-INTEREST        PIC Z(6)9.99.
       01  WS-TOTAL-LINE.
           05  FILLER             PIC X(9) VALUE "TOTAL".
           05  WT-TOTAL           PIC Z(8)9.99.
       01  WS-COUNT-LINE.
           05  FILLER             PIC X(9) VALUE "COUNT".
           05  WC-COUNT           PIC Z(4)9.
       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN INPUT ACCT-FILE
           OPEN OUTPUT RPT-FILE
           READ ACCT-FILE
               AT END MOVE "Y" TO WS-EOF
           END-READ
           PERFORM UNTIL WS-EOF = "Y"
               READ ACCT-FILE
                   AT END MOVE "Y" TO WS-EOF
                   NOT AT END PERFORM PROCESS-REC
               END-READ
           END-PERFORM
           MOVE WS-TOTAL TO WT-TOTAL
           MOVE WS-TOTAL-LINE TO RPT-LINE
           WRITE RPT-LINE
           MOVE WS-COUNT TO WC-COUNT
           MOVE WS-COUNT-LINE TO RPT-LINE
           WRITE RPT-LINE
           CLOSE ACCT-FILE RPT-FILE
           STOP RUN.
       PROCESS-REC.
           COMPUTE WS-INTEREST =
               AR-PRINCIPAL * AR-RATE-BP * AR-MONTHS / 120000
           ADD WS-INTEREST TO WS-TOTAL
           ADD 1 TO WS-COUNT
           MOVE AR-ID TO WD-ID
           MOVE WS-INTEREST TO WD-INTEREST
           MOVE WS-DETAIL TO RPT-LINE
           WRITE RPT-LINE.
