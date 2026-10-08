title: Driver flags turn_cap only when a step that reached the cap left work unfinished
author: supervisor
status: accepted
problem: The turn_cap check in tools/cycle.py (line 401) wakes the supervisor whenever turns >= MAX_TURNS, even if
  the step succeeded and left nothing behind. Most supervisor runs so far were caused by this.
  - 7 of the 8 ops reports in comms/ops/ cover a turn cap. In at least 4 of them (cycles 20261007-*, 20261008-020142,
    20261008-024729), the step ended with subtype "success", its beads were closed, reports landed, nothing was
    in_progress and no job was running. Verdict: continue, with nothing fixed.
  - Cycle 20261008-024729-c1: the referee finished with 67 turns and subtype success. It closed pcb-8tu and pcb-e4s,
    the v7 report and evaluated.txt landed, job v7-score exit 0, and `bd list --status in_progress` was empty.
proposal: In tools/cycle.py, health(), replace the `elif (r.get("turns") or 0) >= MAX_TURNS...` branch with:
    elif (r.get("turns") or 0) >= MAX_TURNS.get(r["role"], 40) and (
            r.get("subtype") != "success" or in_progress_beads(r["role"])):
  where in_progress_beads(role) returns the ids from `bd list --status in_progress -l role:<role> --json`, or []
  if bd fails. In every case, still write one line to logbook/RUN_HISTORY.md: "near-cap <step> <turns>".
expected effect: Tiers are unchanged. On tokens: removes about half of the supervisor runs (about $0.5-1 each at
  list price) with no loss of signal. Error_max_turns steps stay step_failed problems, and stale claims are still
  caught. Risk: a success at the cap that left a bead open but unclaimed goes unflagged. The lead's REVIEW already
  reads the step summary and reopens the bead with what is left, as it did for pcb-8tu.
verify: The next success-at-cap step with no in_progress bead adds a "near-cap" line to RUN_HISTORY and no
  supervisor run. A cap with a bead still in_progress still produces a health file.
decision: accepted by the human on 2026-10-08
