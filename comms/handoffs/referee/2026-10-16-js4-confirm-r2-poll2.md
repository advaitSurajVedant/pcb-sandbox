# Referee handoff 2026-10-16 10:09 (cycle 20261016-100242-c1)

## Done
- pcb-2mk2 (in progress): poll only. Run 2 job e9-js4-confirm-r2-20261016-094412 running (heartbeat ok), 20 of 35
  boards finished at 10:07 (row count only, no row read). Ends about 10:30.
- Load 38 at 10:07: the builder's job js5-fast-r1-20261016-100648 (3 jobs) pins CPUs 0-7,16-23 = physical cores 0-7
  (cpu8's sibling is 24), so it does not share run 2's CPUs 8-15,24-31. Noted on the bead; not a set-aside reason.
- registry/pending.txt: nothing unevaluated.

## Next
Unchanged from comms/handoffs/referee/2026-10-16-js4-screen-pass-confirm-r2.md "Next" 1-3: poll; on r2 exit 0 gate
and launch r3 bare (argv in runs/referee/pcb-2mk2/confirm.json jobs[1]); add r3's job id to gain_cfg.json "records"
before its rows exist; after r3: table, then e9_place_gain.py gain_cfg.json, In short + Inputs by hand, close.
Rows: runs/eval/<run>/place-v2-rs/rows.jsonl.

## Open
- A yes queues joint-search@v4 for November's hidden test (October 4 of 4 used); nothing promoted.
