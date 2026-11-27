Build:  cobc -x -o interest interest.cbl
Run:    ./interest          (reads accounts.dat, writes report.txt)

accounts.dat record layout (24 chars, no separators):
  cols  1-8   account id                 X(8)
  cols  9-17  principal, 2 implied dp    9(7)V99   e.g. 001250000 = 12500.00
  cols 18-21  annual rate, basis points  9(4)      e.g. 0350 = 3.50%
  cols 22-24  term in months             9(3)
