# ADR-0002: evaluator e1 and KiCad's pcbnew module in eval/ (accepted 2026-10-07)
Source: comms/rfc/2026-10-07-e1-suites-compare-baselines.md, accepted by the human (commit 3b35dc4).
- e1 = the eval/ tree of commit afba448. eval/VERSION holds "e1". Numbers count only from runs whose eval/ tree
  equals that release (release commit: bead pcb-m9f).
- smoke-v1 (14 KiCad demos, sha256 cd725e12...) is frozen as e1's smoke suite; 300 s wall clock per board, one
  board at a time. Smoke may only reject or be inconclusive; promotion needs a suite with role "dev".
- Initial champion for every suite: null-router. Freerouting 2.4.1 is a reference baseline shown in reports.
- Amends ADR-0001 ("always tools/kicad-cli"): eval/kicad_py.py may run KiCad's own pcbnew module
  (/usr/bin/python3, Debian kicad 9.0.8) for suite builds and the Freerouting adapter (DSN export, SES import),
  because kicad-cli 9.0.8 cannot do either. It refuses any other pcbnew version. Everywhere else: kicad-cli only.
- Router code (router/) may run KiCad's pcbnew module and the numpy that ships with /usr/bin/python3 in a
  subprocess, read and write boards with it, and must refuse any pcbnew version other than 9.0.8 (same check as
  eval/kicad_py.py). The router's output file is judged by the evaluator like any other; eval/ never imports
  router code.
