task: pcb-330 Score fr-keepout v5 on smoke-v1 under e1 (CLOSED); pcb-6sh v5 spread (step 2 launched, OPEN)
cycle: 20261008-014358-c1
did:
- pcb-330: backed up the v5 run to runs/referee/v5-smoke-run-backup. Ran the supervisor recovery: worktree
  runs/wt/e1 at 1e396ba, router restored at 814e00c, run copied in, then score_release.py with --skip-run --notes
  runs/referee/fr-keepout-v5-notes.md --check <quarantined json>. Exit 0. Pin: 7 files, no mismatch. Publish status
  e1, rows_equal [true, true]. The check against runs/quarantine/20261008-012914-c1/ differs in "notes" only. The
  worktree was removed and evaluated.txt has `fr-keepout@v5 814e00c`. Playbook score-candidate-release: bullet -15
  voted up, used ok (3/0).
- pcb-6sh: the slot was free (the builder had not launched v6-wip). Spec runs/referee/fr-keepout-v5-seeds.json is
  the HEAD v6 spec at router commit c2bf1ad (code 6a9af45), seeds 0-4. Launched job v5-seeds-20261008-014937
  (pid 2738932, load at launch 0.10). The bare poll said running. Coldfire and video have no power-typed copper
  layer, so v6 equals v5 on both boards.
results (e1, countable): fr-keepout@v5 on smoke-v1: mean T2 0.853 (v4 0.826), total T1 0, clean pass 3/14, mean T3
  2.0 (v4 16.07), vias 640 (v4 453). coldfire .893 with 0 deletions (v4 .745/157), load-perturbed. video .595 with 0
  deletions (v4 .377/960). vs null-router: inconclusive 14-0-0. vs FR 2.4.1: inconclusive 8-5-1, all 5 conditions
  hold, T2 +0.119 [0.028, 0.248]. Only sonde_xilinx is more than .03 below v4 (.939 vs .970).
next:
- Bare `tools/gpu-run --status v5-seeds-20261008-014937`, as its own Bash call. It needs up to about 50 min
  (10 runs of up to 300 s). On exit 0, write scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v5-spread.md from
  runs/eval/fr-keepout-v5-seeds/smoke/: per seed T2, legalize deletions and FR runtime vs job_timeout;
  min/median/max; a noise threshold. Label it "fr-keepout v6 code (router commit c2bf1ad), informational
  (HEAD eval)". Close pcb-6sh.
- fr-keepout@v6 is pending and unscored. Per the plan queue it comes after pcb-6sh, and it needs the slot. It has no
  referee bead yet, so the lead should create one.
- Lead: consider a score-candidate-release bullet for quarantine recovery (the recipe is above and in my memory),
  until pcb-kak is fixed.
