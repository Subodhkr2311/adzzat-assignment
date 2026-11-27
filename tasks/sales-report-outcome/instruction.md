Our finance team uses `cd /app && python3 -m salesreport <orders.csv>` to produce the
regional revenue summary, and the numbers don't agree with their spreadsheet.
A sample file is in `/app/data/orders.csv`.

Make the command produce exactly this output for **any** valid input file:

**Input:** a CSV with header `order_id,region,amount,status`. `amount` is a
non-negative decimal with at most 2 decimal places.

**Rules**
- Regions are the same region regardless of letter case and surrounding whitespace
  (`" North "` = `north`). Print region names trimmed and in lower case.
- Status is matched the same way (trimmed, case-insensitive):
  `completed` adds the amount to its region, `refunded` subtracts it, and any other
  status is ignored.
- Totals must be exact to the cent (no floating-point drift).
- A region appears in the output only if it has at least one `completed` or
  `refunded` order. Its total may be zero or negative.

**Output** (stdout, nothing else):
- One line per region: `<region>,<total>`, with the total always written with exactly
  two decimals (e.g. `12.50`, `0.00`, `-3.10`).
- Sorted by total, highest first. Ties are sorted by region name A to Z.
- A final line `ALL,<grand total>` (the sum of all region totals; `ALL,0.00` if there
  are no regions).

The program must stay runnable as `python3 -m salesreport <file>` from `/app`, using
only the Python standard library.
