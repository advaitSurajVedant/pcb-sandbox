# Referee handoff 2026-10-16 17:28 (cycle 20261016-170920-c1)

## Done (pcb-it1r step A, the lead's ruling option b; task stays in progress)
- scoreboard/champions.json now holds the e9 block: fr-keepout@v34 provisional on dev-v2-rs (confirmed champion
  fr-keepout@v21 beside it), joint-search@v4 provisional on place-v2-rs (confirmed champion grid packing). dev-v2 (e7),
  dev-v1, smoke-v1 carried unchanged; the e7 block is under "previous". Script runs/referee/pcb-it1r/write_champions.py.
- Placement pin: place-v2-rs inner_router = fr-keepout v34 (router 3d4a87c3, eval_commit ab2f80c, 300 s, seed 0, its
  six switches); previous_inner_router = v21. Every published place-v2-rs number is still under the v21 pin.
- eval/place_suite.py --pin-spec FILE (opt-in whole pin; default v21 untouched), eval/tests/test_place_pin_spec.py,
  PROTOCOL section 11 "Pin move", test_p1_release re-pinned in place. Tree rule (scoreboard/tools/e9_tree_rule.py):
  PIN34 + form "e9+h3+pin34"; the working tree reads ok in that form.
- test_verdict_v23_e7's real-reference test hands the frozen tool the e7 block (tool unedited); it ran and passed.
- Tests: scoreboard 619 pass / 2 skip; eval 449 pass.

## Next (step B)
1. eval/RELEASES line `pin34 <step-A commit> <step-A commit> <doc>`; e9_tree_rule.py ok at that commit.
2. One board first under runs/referee/pcb-it1r/pin_v34.json (check: make_pin_spec.py --check).
3. Re-score jobs back to back with --pin-spec: grid packing, placement-v4, joint-search@v4, joint-search@v5
   (registered; that row is pcb-3wlk's screen, bar = js-v4's row in the same pin). CPUs 8-15,24-31.
Step C: publish, informational; gain tables compare rows under one pin only.

## Open
- No review file exists for c20261016-164638; the ruling is in pcb-it1r's notes (cite those in RELEASES/report).
