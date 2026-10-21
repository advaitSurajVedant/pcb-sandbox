# program.md as it was before the structure-first plan (2026-10-21)

Kept for reference; program.md is the one that counts.

# program.md (human-owned: agents read it, never edit it)

## Goal contract
The end goal (you set it on 2026-10-08): end to end, a schematic in, a placed and routed board out
(docs/PCB_END_TO_END.md). Its headline changed on 2026-10-14 (the clean-boards plan): it counts clean boards; and its
required connections on 2026-10-15 (the group-routing plan): they are the designer's.
- Input, as in Quilter: the schematic with footprints assigned, and a starter board (.kicad_pcb) with the board
  outline, stackup, design rules and netlist. Parts you fix stay where you put them (connectors, mounting holes,
  anything sensitive or locked); every part outside the outline is the system's to place.
- Clean: every required connection made (T2 = 1), no short (T1 = 0), the board intact (T0), P0 passed on placement
  suites, and no error against the board's rule set (below) beyond the designer's own. An error counts unless the
  designer's board (its placement, the suite's reference board, checked once by the scorer with the same rule set and
  severities) has an error of the same type on the same items. Errors that come with the parts or the designer's
  layout (overlapping or broken courtyards, a solder-mask sliver inside a footprint) are not the system's to fix; any
  error on a track or via the system drew always counts, and so does an overlap that involves a part the system placed.
- Required connections: exactly the designer's. A connection is required when the designer's routed board (the dev
  pool's original, runs/fixtures/<board>/raw.kicad_pcb) makes it with copper: tracks, vias or a filled zone, by KiCad's
  own connectivity. One the designer left open is not required and counts neither for nor against a version; one the
  designer made through a zone counts as made on a routed board when that zone, filled, makes it there too. T2 is the
  share of the required connections a board makes legally.
- Rule sets: every board gets one set of design rules, written once by the Referee and frozen with its suite, the way
  a designer sets them for a fab: the standard limits of a common fab process for its layer count (for example
  0.15 mm minimum track and gap, 0.3 mm minimum drill with a 0.6 mm via pad, 0.13 mm annular ring, 0.3 mm copper to
  the board edge), tightened where the board's own rules are stricter, and loosened to the fab's advanced limits only
  where its parts need it (fine-pitch pins, as the designer's board shows); net classes from the designer's board
  (power and ground keep their wider widths). Each net is routed at its class width, narrowed only for a short neck
  between fine-pitch pins and never below the minimum: no width changes along a wire otherwise. Pad and via joints
  get teardrops. The router routes to the rule set and the scorer checks against it (KiCad DRC with the board's rule
  set); it replaces e8's per-net designer-width rule. Until the router adds teardrops on every board, joints without
  one are reported next to the clean count instead of counted as errors.
- Headline: the number of clean boards, per suite and per size band (small: up to 120 pads; medium: 121 to 250;
  large: over 250), on the router suite (dev-v2) and the placement suite (place-v2), at 300 s per board for routing
  and 600 s for placing and routing. Mean T2, the error count and the layout numbers (Plateau and pivot rules) are
  reported next to it, never instead of it.
- Tiers, compared lexicographically as before: P0 placement, then T0..T5 of docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md
  §1.1 on the routed board. Only DRC-legal copper counts as a completed connection. Changes to this section need you.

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
M2 (from 2026-10-14, the clean-boards plan): more clean boards. Every promotion must add clean boards on dev-v2 or
place-v2 under the clean rule; after each one the lead writes the clean count per size band in STATUS.md (Now).

## Method direction
Changed on 2026-10-14 (the clean-boards plan) and on 2026-10-15 (the group-routing plan); why:
docs/PCB_CLEAN_BOARDS_PLAN.md and docs/PCB_GROUP_ROUTING_PLAN.md. The lead runs each line in comms/plans/methods.md.
It may reorder lines that haven't started, or add new ones, with one line of reasoning in the ledger. Edit this list
to steer it.
1. group routing (the router line, fr-keepout; active, the main builder budget): plan the routing before drawing it,
   the way a designer does, then finish every board until it is clean.
   a. Groups: find the connections that travel together: their pins start close together and end close together (one
      part to another, a bus, a connector to a chip), or their straight lines cross the same stretch of board side by
      side.
   b. Corridors: route each group as one wide wire (its wires side by side at the rule set's minimum pitch) on a
      coarse grid that knows how much room each passage has. Where two corridors cross, one of them changes layer
      there, with all its vias together in one staggered block.
   c. Order: the hardest first: the widest groups and the groups through the tightest passages, then the escapes from
      fine-pitch parts, then single wires. Inside a group, pin order sets lane order; when the order flips between the
      two ends, the via block is where the wires swap.
   d. Lanes: each wire follows its corridor's center line shifted by its lane, so corners stay concentric and the
      spacing stays at the minimum; the wires fan in from the pins in order and split up at the far end.
   e. Freerouting routes the rest with the groups fixed; a pull-tight pass then closes the gaps left over without
      changing which side of anything a wire passes; then the finisher's repair loop (the scorer's own DRC, repair,
      check again, keep the best board seen) and teardrops last.
   Every net at its rule-set width and gaps (no width changes along a wire except the necks the rule set allows).
   Work on the closest boards first (fully routed with 1 to 5 errors, or 97% or more routed with no error), then by
   size, small to large. The placement suite keeps its pinned inner router until a router version under this plan is
   promoted; then the pin moves to it.
2. placement (Placer and Joint search, one side line; at least 1 builder step in 4, in blocks of 2 or more): placements
   that make the groups easy (parts that share many connections close together and lined up), scored on place-v2.
3. grouping model (queued; the GPU budget): learn from the designers' routed boards which connections they group,
   where their vias cluster and in what order they route; it starts once the planner's first version is scored, and it
   counts only by raising clean boards or the layout numbers.
Not now: an own router from scratch (the planner and its lanes are the part of one that pays), new suites, scorer
features beyond the rules in this file.

## Plateau and pivot rules
Simplified on 2026-10-14 (the clean-boards plan; the layout numbers came with the group-routing plan, 2026-10-15);
promotion changed on 2026-10-16 (the provisional-champion plan); this replaces the longer rules that were here.
- One number decides: clean boards under the Goal contract. A version is a gain when, against its line's best on the
  same suite, it makes at least 2 more boards clean in every run (or 1 more large board), makes no board that was
  clean in every run unclean, adds no T0 or T1 failure, and its mean T2 falls by at most 0.005.
- Layout numbers, reported for every scored board, the version's beside the designer's: wires side by side (the share
  of wire length running next to another net's wire at up to 1.25 times the minimum gap), wasted gaps (gap area wider
  than the minimum but too narrow for another wire), via spots (vias within 1.5 mm of each other count as one spot)
  and area per required connection (wire length times width plus gap). At equal clean boards, a version that is
  better on at least two of them and worse on none is a gain too.
- Fast loop: the builder tries each change first on the boards it targets plus 5 boards that are clean now (its own
  runs with the scorer, informational: minutes, not hours) and submits a candidate only when it fixes at least one
  target board and breaks none. The Referee screens a candidate with one run of the whole suite, and runs it 3 times
  only to confirm a gain before a promotion.
- Promotion (provisional champions, 2026-10-16): a confirmed gain makes the version its line's champion at once,
  marked provisional in scoreboard/champions.json (status "provisional", with the last champion the hidden test
  confirmed beside it); the pin of the placement suites' inner router moves to a new router champion the same way.
  Nothing waits for the hidden test. It checks the newest provisional champion against the last confirmed one at the
  next run available (at most 4 hidden-test runs a calendar month, one per decision; one run covers the provisional
  champions before it): "not worse" (no fewer clean boards, no more T0 or T1 failures) confirms it; a no rolls the line
  back to the last confirmed champion, the pin with it, and the versions promoted since are screened again against it.
- Plateau: 6 builder steps in a row on a line without a gain. Then the lead writes in the ledger, in at most 5 lines,
  which failure cluster the next steps attack (the largest group of failing boards by error type in the newest
  scores), or parks the line with the condition that would reopen it.
- Measuring is capped: at most 1 step in 5 (Referee steps, and builder steps on eval/, scoreboard/ or reports) goes to
  measuring, re-measuring or scorer work; the rest goes to making boards clean. The lead keeps the share of the last
  20 steps in STATUS.md (Now) and cuts measuring tasks while it is above that.
- The scorer is frozen: after the releases approved in this file (e9, and e10 if needed) no evaluator release, suite
  change, re-measuring campaign or report-format change, unless you ask for one or a scorer bug makes a board count
  wrongly (then one fix and one release request, decided in pcb inbox). Scores compare within a release; nothing is
  measured again only to compare across releases.
- No waiting cycles: when the next useful step needs your answer, the lead asks once (a request, or a "[human]" note),
  gives the builder and the Referee work that doesn't depend on it, and if there is none, writes a line starting with
  "WAITING FOR OWNER:" (and the question) at the top of STATUS.md's Now section. pcb then pauses the cycles until you
  answer. The lead removes that line once the answer is in.
- None of this needs your approval beyond "Needs your approval". The lead notes gains, plateaus and parks in STATUS.md.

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

## Approved by you (2026-10-14)
The clean-boards plan; these need no request:
- The clean rule and the per-board rule sets in the Goal contract, and the one evaluator release that implements them
  (e9): the rule sets written and frozen, the designer's boards checked once against them, the designer's own errors
  left out of the count, its tests and canaries, and one scoring run each of the champion and the newest versions
  under it. Nothing else goes into that release.
- The finisher line with its repair loop inside the router's 300 s, the fast loop, the measuring cap, the scorer
  freeze and the pause when the lead waits for you (program.md above).
- Stopping the remaining e8 re-measuring waves; the e8 scores already written stay as they are.

## Approved by you (2026-10-15)
The group-routing plan; these need no request:
- The required connections in the Goal contract and the four layout numbers in the scorer's rows and reports: inside
  e9 if e9 isn't released yet, else in one release of their own (e10) with nothing else in it, and one scoring run each
  of the champion and the newest versions under it.
- The group planner (groups, corridors, via blocks, order, lanes and the pull-tight pass) in the router line, inside
  the router's 300 s.
- Reading the designers' routed boards (runs/fixtures/, fetching the missing ones with ~/pcb-data/fetch-more.sh) to
  find their connections and to label groups, via clusters and routing order. Never for the hidden test's boards.

## Approved by you (2026-10-16)
The provisional-champion plan; these need no request:
- Promotions no longer wait for the hidden test (Plateau and pivot rules, Promotion). Router v34, whose gain over
  Router v30 the Referee confirmed on the router test set under e9, becomes the provisional champion now, and the
  placement suites' inner router moves from v21 to v34; placement's own champions follow the same rule.
- The first hidden-test run of November checks the provisional router champion against Router v21, the last one it
  confirmed.
