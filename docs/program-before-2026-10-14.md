# program.md as it was before the clean-boards plan (2026-10-14)

Kept for reference; program.md is the one that counts.

# program.md (human-owned: agents read it, never edit it)

## Goal contract
The end goal (you set it on 2026-10-08): end to end, a schematic in, a placed and routed board out
(docs/PCB_END_TO_END.md).
- Input, as in Quilter: the schematic with footprints assigned, and a starter board (.kicad_pcb) with the board
  outline, stackup, design rules and netlist. Parts you fix stay where you put them (connectors, mounting holes,
  anything sensitive or locked); every part outside the outline is the system's to place.
- Tiers, compared lexicographically as in docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md §1.2: P0 placement (the placed
  board equals the input except the free parts' positions and rotations; every free part inside the board area
  and outside footprint keep-outs; no courtyard overlap that involves a free part; must pass, else the result is
  void), then T0..T5 of §1.1 on the routed board (T0 against the placed board; T5 with absolute routed length, not
  the ratio to HPWL).
- Headline: the clean-pass rate (P0 passed, T2 = 1, T3 = 0) on the frozen placement suite, at 600 s per board (300 s
  of placement plus 300 s of routing, or 600 s for a search that interleaves them). Suites whose boards come placed
  (dev-v1, dev-v2, smoke) stay as the inner router's tests.
Only DRC-legal copper counts as a completed connection. Changes to this section need you.

## Versions and conventions
- KiCad 9 or 10 through tools/kicad-cli (a system KiCad >= 9, or the KiCad 10 AppImage setup_pc.sh puts in
  ~/opt/kicad). Net syntax differs: (net 3 "GND") in 9 vs (net "GND") in 10; read both.
- Freerouting 2.4.x through tools/freerouting (bundled Java 25 runtime, headless), always with a time cap.
- Machine: Debian 12, AMD GPU (ROCm). PyTorch's ROCm build: approved for the GPU check and the predictor
  (see Approved by you).
- Units mm, KiCad board coordinates (y down). One ADR per convention in docs/decisions/.
- Default fab rule set for synthetic boards: 0.15 mm track width and clearance; vias 0.3 mm drill / 0.6 mm diameter.

## Budgets
- Per role run: turns lead 40, referee 60, builder 60 (tools/cycle.py); wall clock 90 min.
- Unattended cycles: 100 per day (read tools/token_report.py before raising it).
- GPU: one job at a time (PCB_MAX_GPU_JOBS) until a Trainer role exists.
- Pause everything: create a file named STOP in the repo root.

## Needs your approval
Evaluator releases (eval/VERSION), goal-contract changes, new tools, packages or network sources, data deletion,
anything under .claude/ or ops/, and every test-suite run.

## Test-set exclusions
- Do not fetch: PCBWorld D3, PCBench.

## Current milestone
M1: trustworthy evaluation, now for placement too: the placement suite and the end-to-end score (STATUS.md,
docs/PCB_END_TO_END.md).

## Method direction
The methods to try, in this order: the end-to-end plan you approved on 2026-10-08 (docs/PCB_END_TO_END.md), on top
of the strategy review (docs/PCB_STRATEGY_REVIEW.md). The lead runs each one as a method line in
comms/plans/methods.md under the plateau and pivot rules below. It may reorder lines that haven't started, or add
new ones, if it writes one line of reasoning in the ledger. Edit this list to steer it. Write "(pinned)" after a
line to keep it going whatever the rules say. When this list changes, the lead updates the ledger at its next PLAN:
a line no longer listed is retired (with a History line), a new line is queued, the first listed line after the
active one becomes exploring, and any other line that was exploring is queued.
Measure first (no line; it comes before new method work): the Referee's noise runs, the hidden-test harness
(tools/holdout), the 5-minute quick suite, a dev suite of real boards from ~/pcb-data/pcbench, the placement suite
with its end-to-end score (docs/PCB_END_TO_END.md §3-4), and a check that PyTorch runs on this GPU. When kit 7.1
came to a running sandbox, setup created tasks for the last two and for the first placer (label end-to-end);
otherwise the lead creates them.
1. fr-keepout, the inner router: finish the fixes in progress (when this was written: v20, zone stitching for
   bms-c1) and the Freerouting 2.5.0 check, then the lead parks it as the frozen inner router and the next line
   becomes active. The freeze is not a plateau: it needs no noise floor, and the 30-real-board reopen doesn't apply.
   It gets only fixes that the Referee or the other lines need. It reopens only if its real-board mean T2 on the
   current dev suite falls by more than the noise floor below its score when it was parked, or placement-suite
   boards fail for routing reasons.
2. placement: a classical placer in router/place/ (global placement, legalization, annealing;
   docs/PCB_END_TO_END.md §5). Gate 2: P0 passes on every placement-suite board.
3. joint-search: tree search over typed moves (place, rip-up, route; docs/PCB_END_TO_END.md §2), with heuristics
   and the routed result standing in for the predictor until it qualifies. It starts with rip-up and route moves on
   placed boards (a dev suite) and adds place moves once placement is past gate 1. Kit 7's rip-up search, net-order
   search and learned controllers are parts of this line now.
4. predictor: a routability predictor in router/learn/, trained on the GPU; its gates are in the rules below. Only
   once it has passed gate 2 may it prune the search's moves.
5. own-router: only if the inner router is the bottleneck (docs/PCB_END_TO_END.md §5, line 4).
The inner router is one pinned version: fr-keepout's frozen version. The placement suite is released only after the
freeze, and its release records that version; screening before then uses fr-keepout's best scored version (the
ledger's best), and the Referee repeats the routing check with the frozen version before the release if the two
differ. The end-to-end scorer and the search use the pinned version; it changes only through a new release.
Placement code goes in router/place/ and learning code in router/learn/.
Alongside any line: the Referee keeps every scored board's DRC JSON and tier vector under runs/ (E0), for dev suites;
the hidden test's stay private.
Not now: GPU routing, a learned model of the board geometry (docs/PCB_WORLD_MODELS.md §4), and tuning fr-keepout
for small gains.

## Plateau and pivot rules
The lead applies these at every PLAN and REVIEW and keeps the counts in comms/plans/methods.md; the Referee supplies
every number. Results count only from the Referee, compared within one evaluator release and suite. A builder step
is one builder run in a cycle; method work, fixes included, counts against its line.
- Noise floor: after any evaluator, suite or champion change, the Referee runs the champion 3 times on the suite
  (A/A runs) and records each board's spread (the standard deviation of its T2 across the runs; a board is noisy if
  its spread is above 0 or its clean status flipped) and, for the real boards and the synthetic boards separately,
  the standard error (SE) of a difference of two mean T2s. A group's noise floor is 2.5 × its SE, and at least 0.005.
  Until the first noise floor exists, steps still count but no line plateaus or is parked.
- Real boards decide: gains are judged on the suite's real boards only. The synthetic boards guard against
  regressions: a version whose synthetic mean T2 falls by more than their noise floor is never a gain.
- Best: a line's best is its version at its last gain. Smaller improvements don't move it, so they add up until one
  counts. When a line opens, or after an evaluator or suite change, its next scored version is its best and its
  steps without a gain count from 0 again.
- Gain (any one; the Referee may re-run the boards that changed once, decided before it sees their new scores):
  - the real boards' mean T2 rises by at least the larger of their noise floor and min(0.01, a quarter of what is
    left to 1.0);
  - 2 or more real boards become fully legal and clean, none becomes unclean, and the re-run confirms it;
  - one real board rises by 0.10 T2 or more, confirmed by the re-run, while no real board falls by more than
    max(0.03, 3 × its spread); a board that falls further is re-run once before the version is rejected.
  A new T0 or T1 failure is never a gain. Runtime or via savings don't count until dev is fully legal; from then
  on, a gain is a promote decision in the Referee's comparison with the line's best.
- New champion: the Referee re-runs its noisy boards twice and uses the average as the bar to beat.
- Counting: a builder step counts once the version it produced has a Referee result; a step that produces no
  version counts when it ends. A line's record is its gains and counted steps since it opened; it never resets.
- Plateau: W builder steps in a row without a gain. W is set from the line's record when the line opens, at each
  gain and when it passes gate 3, and holds until the next of these: with p = (gains + 1) / (counted steps + 4), W is
  the smallest whole number with (1 - p)^W <= 0.05, kept between 5 and 15 (p 0.5 gives 5, 0.4 gives 6, 0.3 gives
  9, 0.25 gives 11, 0.2 gives 14).
- Small changes: a plateaued line gets at most 4 more builder steps. Each tries one small change, different from the
  others, aimed at the biggest failure cluster in the newest Referee report: fix one cause, sweep one setting,
  remove one part, change the net order. A gain puts the line back to normal work, with a new W.
- Pivot: when the small changes are used up and the last one has a Referee result without a gain, the line is
  parked. Its best version stays (code, scores, and champion or baseline status). The ledger gets a post-mortem of
  at most 5 lines: best result, where it is stuck, what was tried, the likely reason, and what would justify
  reopening it. The main builder budget moves to the next line. A parked line only gets fixes the Referee needs.
- New lines run on gates instead of W until they pass gate 3: gates at 3, 9 and 27 builder steps (2, 6 and 18 for a
  wrapper around an existing tool). Gate 1: legal output end to end. Gate 2: the line's own milestone, written in
  the ledger when the line opens. Gate 3: its best beats the champion by the Gain rules, then the hidden test says
  yes to "better". A residual line (one that routes what the champion leaves) is scored, at gate 3 and on the
  hidden test, as the champion followed by the line. No comparison with the champion's level before gate 1. Between
  gates 1 and 3, a line that isn't residual stops early when the least-squares line through its versions'
  real-board mean T2 over its last 7 to 10 builder steps (at least 3 versions), extended to gate 3, ends below the
  champion's real-board mean T2. A missed gate or an early stop counts as a plateau.
- Shares: the next line gets at least 1 builder step in 4, and 1 in 2 while the main line is in small changes, in
  blocks of 2 or more consecutive steps (for example 6 main, then 2 next), not one step at a time.
- Reopen: a parked line comes back only on a trigger (its reopen condition is met, or a new component or model
  answers its post-mortem), for 6 to 9 builder steps, at most twice a month; no gain, and it is parked again. A line
  parked while the suite had fewer than 30 real boards also comes back once a suite with 30 or more is official,
  outside that limit. A line parked again after 2 reopens is retired: only you bring it back.
- The champion stays: a pivot never demotes it. A new line takes over only through a normal promotion.
- Placement and joint-search lines use the placement suite, where every board is real (a joint-search version
  without place moves is scored like a router version, on the dev suite). A version that fails P0 on any board is
  never a gain; otherwise the Gain rules apply as written to the end-to-end result (P0,
  then T0..T5 on the routed board), with noise floors from the Referee's A/A runs of the whole pipeline. The
  suite's champion is the best pipeline so far (a placer plus the pinned inner router); grid packing until a placer
  is promoted. A board that fails P0 scores T2 = 0 and counts as a T0 failure, on the suite and on the hidden test.
  On the hidden test, a placement version runs as the champion router does: the Referee's eval script converts the
  holdout boards with its frozen copy of the conversion (in eval/) and applies the placement suite's filters to them
  (about 40 boards, in a fixed seeded order).
- The predictor is judged on an evaluation set the Referee builds once and freezes with a release: at least 10
  placements (placer variants and perturbed human placements) of each of at least 20 placement-suite boards, routed
  by the pinned inner router. Its score is the mean over those boards of the Kendall tau-b between its prediction
  and the routed result (T2, ties broken by T3); no board by those boards' authors may be in its training data.
  Gate 1: a trained model scored on that set, end to end. Gate 2: mean tau 0.6 or more. Gate 3: ranking moves with
  it raises the joint search's result by the Gain rules. Its gain: mean tau up by at least 0.05 and by more than
  twice its standard error. Its early stop uses mean tau, with 0.6 as the bar, in place of the champion's mean T2.
- The hidden test (~/pcb-data/holdout, about 200 real boards that no agent sees): the Referee runs it only with
  tools/holdout, which runs a committed eval/ script in a sandbox of its own (no network, the repository read-only),
  keeps every per-board result private and answers yes or no. At a line's gate 3 the question is "better": at
  least 0.005 mean T2 above the champion. Before a promotion it is "not worse": at most 0.005 below the champion.
  Both also need no more T0 or T1 failures than the champion. At most 4 runs a calendar month, one per decision. A
  no counts as a missed gate, or stops the promotion (the champion stays). Freerouting 2.5.0 was developed on these
  boards, so a yes for a switch of Freerouting version proves less; the Referee says so in its report.
- None of this needs your approval. The lead notes plateaus, gates, pivots and reopens in STATUS.md (Now), and `pcb`
  and the dashboard show the method lines. When no line is left in the queue, the lead adds new ones.

## Approved by you (2026-10-08)
These need no request; everything else under "Needs your approval" still does.
- Freerouting 2.5.0, installed next to 2.4.1 in ~/opt/freerouting/candidates. Select it per run with
  PCB_FREEROUTING_VERSION=2.5.0 tools/freerouting ... (or PCB_FREEROUTING=<that folder>/bin/freerouting). 2.4.1
  stays the default; a router version may switch to 2.5.0 once the Referee shows it is better under KiCad DRC.
- Real boards in ~/pcb-data: pcbench/ is the dev pool for building suites, placement suites included (agents read
  it, never change it); holdout/ is the hidden test: no agent reads it, and only tools/holdout runs it, as the rules
  above say. Licenses vary, so none of it leaves this PC. A new suite still becomes official only through the
  Referee's evaluator-release request.
- Fetching more files of the dev-pool boards (raw.kicad_pcb, the original routing, and the others that
  ~/pcb-data/README.md lists) with bash ~/pcb-data/fetch-more.sh <folder under runs/> <file>..., from the commit in
  ~/pcb-data/SOURCE.json. Never for the hidden test's boards.
- The method order and the plateau and pivot rules above.
- The end goal and the placement tiers in the Goal contract (kit 7.1, docs/PCB_END_TO_END.md).
- PyTorch's ROCm build for the GPU check and the predictor: run.sh adds torch to pyproject.toml (your file) with
  the ROCm index from download.pytorch.org; this is that approval. GPU jobs run through tools/gpu-run with uv run
  python. Other new packages still need a request.
