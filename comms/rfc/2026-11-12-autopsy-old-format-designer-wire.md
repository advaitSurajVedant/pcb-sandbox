# RFC: the failure check reads no designer wire on old-format boards

Status: open · From: lead · 2026-11-12 · Needs: owner (tools/ is yours)

In short: our failure check (the script that compares our boards with the designer's) reads 0 mm of the designer's
wire on the P8000 board, because that board is saved in an older KiCad format where net names have no quotes. So
every number for that board that uses the designer's copper is wrong: the designer's via count in the brief (27), how
much of the designer's side-by-side wiring we keep, and the bus score. The builder found it while measuring the P8000
bus test and worked around it with its own reader. The question: may the builder fix the reader in the shared check
(A), or should we keep using the side reader for that board only (B)? Fixing it (A) costs one small builder step and
may change the bus score of the whole set a little (it adds that board's designer wire); B costs nothing now but the
brief keeps showing wrong numbers for P8000. I'd pick A. With no answer, B: our P8000 gates use the builder's own
reader and the brief's P8000 designer numbers are not quoted.

## Detail
- Found in E516 step 1 (scripts/e516_blockers.py parses the designer file itself; tools/autopsy.py returns 0 mm
  designer wire for pcbench__P8000_WDC_Emulator: old s-expression, unquoted net names).
- Fix: accept unquoted net names in the designer-copper parse; add a test on the P8000 file; re-run
  `autopsy.py bundles` once and report the bundle-score change.
- Other old-format boards in the dev set may be hit too; the fix step should list which.
