# program.md (human-owned: agents read it, never edit it)

## Goal contract
Tiers T0..T5, compared lexicographically, exactly as in docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md §1.
Only DRC-legal copper counts as a completed connection. Changes to this section need you.

## Versions and conventions
- KiCad 9 or 10 through tools/kicad-cli (a system KiCad >= 9, or the KiCad 10 AppImage setup_pc.sh puts in
  ~/opt/kicad). Net syntax differs: (net 3 "GND") in 9 vs (net "GND") in 10; read both.
- Freerouting 2.4.x through tools/freerouting (bundled Java 25 runtime, headless), always with a time cap.
- Machine: Debian 12, AMD GPU (ROCm). PyTorch ROCm wheels at the learning milestone, not before.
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
M1: trustworthy evaluation (see STATUS.md).

## Method direction
The routing methods to try, in this order: the strategy review you approved on 2026-10-08
(docs/PCB_STRATEGY_REVIEW.md). The lead runs each one as a method line in comms/plans/methods.md under the plateau
and pivot rules below. It may reorder lines that haven't started, or add new ones, if it writes one line of reasoning
in the ledger. Edit this list to steer it. Write "(pinned)" after a line to keep it going whatever the rules say.
Measure first (no line; it comes before new method work): the Referee's noise runs, a breakdown of every real-board
loss by cause, the hidden-test harness (tools/holdout), a 5-minute quick suite for screening variants, and a dev
suite of real boards from ~/pcb-data/pcbench. When kit 7 came to a running sandbox, setup created tasks for these and
for the first fr-keepout steps (titles start with [measure] or [fr-keepout]); otherwise the lead creates them.
1. fr-keepout (the Freerouting line): a per-board portfolio (plain Freerouting and the keep-out pipeline side by
   side; the pipeline keeps the best legal result by its own KiCad DRC check, never by dev labels or board names);
   the KiCad-to-Freerouting handoff (other nets kept out of zones, room for thermal spokes, the strictest clearance,
   a board-edge keep-out band); rerouting instead of deleting; Freerouting 2.5.0 once the Referee confirms it.
2. own-router: first a residual router, legal by construction, for the connections the Freerouting line leaves
   (blocker rip-up as in KiCadRoutingTools), then a full negotiated-congestion router (PathFinder).
3. ripup-search: targeted rip-up and reroute search (large-neighborhood search) around the remaining failures, with
   the plain router as the repair step.
4. search: AlphaZero-style search over net order (docs/PCB_WORLD_MODELS.md §3.4), only if an order probe says order
   matters (20 to 64 random net orders and cost perturbations per failing board rescue at least 10% of the
   failures); then S1 must beat those restarts at equal wall-clock time on real boards before S2 or S3 start.
5. controllers: learning that steers the router instead of replacing it: evolve one narrow function (net priority,
   rip-up cost) on the quick suite; surrogates judged only by the decisions they improve; S2/S3 only behind their
   gates, and only after PyTorch is shown to run on this GPU.
Alongside any line: the Referee keeps every scored board's DRC JSON and tier vector under runs/ (E0), for dev suites;
the hidden test's stay private.
Not now: GPU routing (it buys speed, not completion), and a learned model of the board geometry
(docs/PCB_WORLD_MODELS.md §4).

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
- Real boards in ~/pcb-data: pcbench/ is the dev pool for building suites (agents read it, never change it);
  holdout/ is the hidden test: no agent reads it, and only tools/holdout runs it, as the rules above say. Licenses
  vary, so none of it leaves this PC. A new suite still becomes official only through the Referee's
  evaluator-release request.
- Fetching more files of the dev-pool boards (raw.kicad_pcb, the original routing, and the others that
  ~/pcb-data/README.md lists) with bash ~/pcb-data/fetch-more.sh <folder under runs/> <file>..., from the commit in
  ~/pcb-data/SOURCE.json. Never for the hidden test's boards.
- The method order and the plateau and pivot rules above.
