title: Approve evaluator release e1 (tier vector + canary gate) by committing eval/VERSION
author: referee
status: superseded by comms/rfc/2026-10-07-e1-suites-compare-baselines.md (lead, 2026-10-07)
problem: No result counts until an evaluator release exists (STATUS.md, M1). The per-board metric and the
  canary gate are now built and pass (pcb-cjx):
  - `uv run python -m eval.run_canaries` -> {"total": 17, "flagged": 17, "missed": [], "controls": 5,
    "false_positives": []} (each canary must raise its expected flag, not just any flag).
  - `uv run pytest eval/tests` -> 79 passed.
  - Unmodified routed demos score clean_pass (T0 ok, T1 0, T2 1.0, T3 0): ecc83-pp, ecc83-pp_v2, sonde xilinx,
    pic_programmer, StickHub, carte_test, kit-dev-coldfire, video.
  Findings that shaped the design (all verified on kicad-cli 9.0.8, details in eval/README.md):
  1. KiCad reports at most 199 violations per type and 499 unconnected items: on big boards the raw count
     under-reports missing connections (video: 499 reported, 1458 real). e1 counts exactly by net partitioning
     and prunes illegal copper iteratively.
  2. KiCad silently re-nets a mislabelled track to the net of the pads it touches, and gives no error for
     copper fully outside the board or for floating copper (warnings only). e1 adds two own checks
     (eval_copper_outside_board, eval_net_mismatch) and forces dangling tracks/vias to error.
  3. An input project can set unconnected_items or shorting_items to "ignore"; e1 forces a fixed severity
     policy (metrics.POLICY) over the input's rules.
proposal: Release e1 = eval/ at the commit that adds this RFC, with eval/PROTOCOL.md as the protocol
  (remove its DRAFT line on approval). Human action: commit eval/VERSION containing
      e1 <commit sha of this RFC's commit>
  Decisions for the human, beyond yes/no:
  a. Floating copper policy: e1 counts every dangling track/via (including stubs) as a T3 error. Agree?
  b. Copy check threshold: flag when >= 50% of a registered reference's copper items are reproduced exactly.
  c. compare.py, suite manifests and Freerouting smoke baselines are the next referee task. PROTOCOL.md §4-6
     already fixes their rules (tolerances, bootstrap, gate), so building them implements e1 rather than
     changing it; each suite manifest is announced by RFC with its sha256. Alternatively, approve e1 only
     after they exist.
expected effect: results become countable under a frozen definition; no tier values change for anyone yet.
  Cost per board about 1 s (small) to 19 s (video, 2118 pads); canary gate about 40 s per evaluation.
verify: on the approved commit, `uv run python -m eval.run_canaries` exits 0 with 17/17 and no false
  positives; `uv run pytest eval/tests` passes; reports carry "evaluator": "e1".
rollback: delete eval/VERSION; nothing counts again until a new release is approved.
decision: accepted by the human on 2026-10-07
