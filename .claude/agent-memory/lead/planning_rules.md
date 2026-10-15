---
name: planning-rules
description: Lead planning lessons: where generated boards go, what to check before re-planning, stale "run in progress" notes, long eval runs, orphaned agent commit hashes, RFC filenames in beads get auto-closed, gpu-run needs committed code
metadata:
  type: project
---
- A spec that repairs a schema test: count EVERY key of the test's set per class of line in the same PLAN (one
  jq with has()), not only the keys the failure message names (REVIEW c20261010-064838, pcb-gu9). I counted 2 of
  11 keys (sha256_reference, pads) and wrote "asks the other 9 keys plus role"; 38 of the 102 role lines (family
  "placement") lacked license and routable_nets too, so the builder loosened the test to 8 keys for all 102, and
  the 64 lines that have both keys are no longer asked for them. **Why:** an option written from a partial
  count forces a deviation, and the builder's widest-fitting fix drops checks the data would pass. **How to
  apply:** the spec names the key set per class of line from the count; in REVIEW of a loosened test, count
  which lines needed it and write what the test no longer asks of the rest.
- A wait PLAN checks FIRST that `bd ready -l role:builder --json` and `-l role:referee --json` are both empty
  (PLAN c20261010-041422). tools/cycle.py nothing_ready() lets the driver wait on a live gpu-run job only then;
  in_progress beads don't count. Two READY referee beads (pcb-k9f, pcb-n03) sat behind the in_progress scoring
  bead and could not run beside the verdict job, yet they kept a cycle starting every 9 min for 4 PLANs.
  **Why:** each wait cycle costs a lead PLAN and REVIEW that can only note "still running".
  **How to apply:** snooze such beads (`bd defer <id> --until=+3h`, bd note with the reason, read .defer_until
  back), create no ready bead during the wait, and list the undefers on a [lead] line of STATUS Next. The cost:
  no cycle reads `uptime` beside the job, so the scoring bead asks the Referee for `uptime` and the `some` line
  of /proc/pressure/cpu at the launch and at the verdict step (total= is cumulative microseconds; calm rate
  .06 s per min on 10-10, limit not calibrated). `sar` is installed but the lead's Bash asks approval for it.
- A wait PLAN with no builder task is the time to rewrite the deferred bead's spec (PLAN c20261010-040541). The
  handoff had left two things "for the PLAN that undefers pcb-x07" (a stale "NEXT = STEP 1c" text of 12.8k chars,
  and whether step 2 also routes two boards at a second setting); that PLAN will be the verdict one, with the least
  slack. **Why:** deciding and rewriting in the wait cycle cost about 6 tool calls and leaves the later PLAN one
  bd undefer. **How to apply:** in a wait cycle, after the no-builder-task check, open the deferred bead: if its
  header names a finished step or the last handoff postpones a decision about it, write the new text to
  runs/lead/<bead>-desc-<cycle>.md, bd update --body-file, read status and length back, keep it deferred. Give
  an informational extra column a pre-written reading (what result sends the next task where). Before a "which
  boards can never be clean" question: jq .rule and .filter_counts of the suite manifest under data/manifests
  (place-v1 drops input-error boards at selection, so only the routed ceiling is open).
- A [measure] bead over stored runs: search the ledger and count the rows first (REVIEW c20261010-034313). pcb-spy
  ("do static placement numbers go with routed loss?", 4 stored Referee runs) cost a builder step and came back
  with the answer comms/plans/methods.md already held from pcb-byh step 1, on the same 35 rows: the 4 runs held
  35, 1, 1 and 1 usable rows, not 4 x 35. I had checked the folder layout, not the row counts. **Why:** a wait
  cycle tempts me to fill the builder's slot; a repeat costs a step and adds no evidence. **How to apply:** in
  the same PLAN, `rg -n "<the question's key words>" comms/plans/methods.md` and `wc -l` each run's rows.jsonl
  before writing the bead; if the answer is there or the rows are too few, give the builder no task. The spec
  says: open stored boards from a copy under the bead's own run folder (pcb-spy changed the folder times of the
  Referee's stored runs and rewrote an older table by importing a script that runs main() on import), and
  runs/ is git-ignored, so "git shows no change" is no check for a file there.
- Wait cycles and gate budgets (PLAN c20261010-031614). While a verdict job blocks routing for several cycles, every
  builder step on the exploring line still counts toward its gate (placement: 9 steps), even a step that only
  checks the routing gate. **Why:** pcb-x07 would have spent placement steps 7 to 9 on gate checks before its
  routed test and before place-v1 could be released. **How to apply:** give the line ONE no-routing diagnostic
  step that makes the routed test decisive (first check, a static sweep of the same option, the pick rule for
  what gets routed fixed before routing), then bd defer its bead and put a no-line measurement bead in progress
  for the builder; give the Referee a stored-row diagnosis under its scoring claim (no eval/ edit while a
  candidate's jobs are in flight). When a gate will fall due before its suite can be released, write it on the
  [human] line at that PLAN; do not pick a lenient reading yourself.
- A REVIEW's "next method step" aim needs a column behind it. My REVIEW c20261010-023509 named "fewer crossings on
  motor and 74Logic" from pcb-3wt's routed-copper crossings; the placement table (compare_v3.tsv) has no crossing
  column, and its motor row showed something else (v3 in .62 of the reference's area, rudy_peak twice), while
  74Logic's row differed again. **Why:** an unrouted connection on a dense 2-layer board is nearly always "crossed",
  so that class names no placement property. **How to apply:** before a method spec names its aim, read the target
  board's row of the existing comparison table in the same PLAN, write the numbers in the spec as a lead, say where
  the second board differs, and make "the table shows what I read" the builder's first check.
- A classification spec with a "rest" class can come back with rest as the biggest group. pcb-3wt: m5 = rest held 40
  of 65 lost connections and the handoff named a cause for it ("router stalled") that no threshold measured; I had to
  split it by its evidence fields in REVIEW (36 crossed on both layers with a via spot). **How to apply:** the spec's
  done-when says: rest split by its evidence fields in summary.json, no cause named for it, and a second measured
  class opened if rest is above a third. A threshold on the last pair of passes (m3) is one sample: ask for the tail.
- A "not reconciled" number in a handoff: check which run wrote the table before calling it noise. compare_v3.tsv's
  T2_v column was v2's draft run (same values as compare.tsv, written before the v3 routes), so the builder picked
  boards by v2's losses. **How to apply:** a spec that selects boards from a table names the column and its run.
- A gate tests the bead title's claim with a line of its own. pcb-3yu's title said the fallback "hands over none of
  its own copper that a DRC error names"; my E1-E4 tested rounds, T0, shorts and T2 only, so dropbot passed while the
  evaluator's loop deleted 17 of its 19 own items (own copper hanging on Freerouting copper pruned in later rounds;
  c015057 REVIEW). **How to apply:** before a spec goes out, write the title's claim as one measurable gate line
  (here: routed deleted_own = 0), and in REVIEW read that column in the table even when every gate says PASS.
- A fix for an evaluator-limit artifact filed in the same cycle as a release request about that limit gives two
  candidates, not one: the old version under the new release (stored boards, no routing) and the fix under the old
  one. v21 trades T2 for fewer prune rounds (mearm .643 -> .571), so under a raised cap v20 is ahead on those boards.
  **How to apply:** have the builder's table carry the old side scored with the limit lifted (it did), and name in
  STATUS which version each answer of the human favours before the scoring bead is written.
- Best rule after a release or suite change: the champion's A/A bar IS the line's first scored version there, so
  the line's best = the champion and the candidate is judged against it. Write that in the ledger row at the PLAN
  that asks for the bar (c012331 REVIEW: the row said "v20's e5 score is its best" for a day while pcb-wfb's spec
  fixed line_gain against the v16 bar; I had to choose the reading after v20's numbers were in, and said so).
  **Why:** a reading chosen after the numbers looks like picking the result. **How to apply:** ledger row and
  scoring spec say the same reference before any candidate row is read.
- "Arithmetic without board X" asked before a re-run: name the class, not the board ("every board with an
  evaluator error row in either run"). c012331: I named NRC2016; the error moved to 4_digit in the re-run and the
  Referee had to add the second variant after seeing the numbers.
- An evaluator error row can move between runs of one candidate. Read prune_rounds over ALL rows of the candidate
  (tiers.detail.prune_rounds; 20 or more = near the cap of 30), not only the row that failed.
- A cleanup loop with a DRC cap: trace what happens after the last allowed DRC (pcb-3yu 1b: the 3rd DRC's drop is
  followed by deleting ALL remaining own copper). A fix step's done-when counts the boards that take that path.
- methods.md is over 450 lines (a whole Read costs about 30k tokens and is cut at 263 lines). Read limit 70 (table,
  History, newest fr-keepout note), then rg -n "^### " and Read the one section needed. Put each new note FIRST
  in its section. Keep the table's "next" cell to the path ahead, never "earlier text".
- A no-routing fix step on a stage of the router needs the board at that stage's ENTRY; check in PLAN that the
  run kept it (c005157 REVIEW: pcb-3yu step 1 had only the final board, so fallback copper against Freerouting
  copper could not be split per item, and its "after" numbers came from an over-wide set that equals the
  evaluator's own loop: true by construction, no evidence).
  **Why:** the builder said so plainly, but the step proved the lead and not the fix; the proof moved to step 2.
  **How to apply:** the spec names the artefact; if it is not kept, step 1's first act is one re-route of that
  board that saves it (foreground only when no verdict job runs), or the spec says the fix is unproven until
  step 2. In REVIEW, an "after" figure made by replaying the scorer's procedure is not a result of the change.
- A fix appended after a deadline-bounded stage: read in the diff how much time the stage leaves (c005157: the
  fallback's batch loop stops with about one DRC left; the cleanup runs 2 DRCs and, at its deadline, drops all
  own copper on the named nets). The routing step's done-when lists per board: rounds, deleted, by_deadline,
  wall time against the budget. Also note when router/ starts calling eval's private functions.
- A candidate's T0 or T1 error row whose verdict is already fixed by a rule (c005157: v20 on NRC2016, "a T0
  failure in either run counts"): do not wait for the verdict with an idle builder. In the same PLAN that launches
  the re-run, diff the candidate's and the champion's router log on that board (2 calls) to find the stage only
  the candidate has, and open the fix block with a no-routing step 1 on the kept routed board.
  **Why:** the verdict could not change, and waiting would have cost a cycle; the log diff named the grid fallback
  (own DRC errors 7 to 15), which v16 does not have.
  **How to apply:** the spec says "a lead, not a cause" and carries a stop rule (the builder's own measurement
  contradicts the lead = no code change); the referee's diagnosis bead stays separate; the version is registered
  only in the routing step, after GATE OPEN.
- A re-run rule fixed before the rows must say how an evaluator error row counts (error is not an integrity
  diff) and whether the re-run can clear it. c001934: my rule said "a T0 or T1 failure in either run counts"; v20's
  first run had one "pruning did not converge" row (T0_integrity_ok true), which e5's board rule scores as a T0
  failure, so one evaluator error could decide "never a gain" for a version with 9 boards up, and I could not
  change the rule after the rows. **Why:** the rule cannot be repaired once rows are open. **How to apply:** in
  the next pre-registered rule, name error rows as their own case (count / re-run decides / unmeasured on both
  sides), and send "how the release counts them" to the human before the run, not after.
- A flag or file:line named in a spec: rg it in that file in the same PLAN. c001934: I wrote "aa_runs.py has
  --boards at line 166"; the line is in run_suite.py, and the Referee had to add board lists to aa_runs.py (an
  eval/ change after the release, a commit before the launch). A candidate's first-run numbers with no verdict
  go under Now in STATUS, not Results (the Referee's draft says they are not a result).
- Before a PLAN puts foreground routing batches on the other CPU group, look at which runs the referee's job is
  in: beside an A/A or baseline run it is fine, beside a candidate's verdict run it is a confound. c232139: the e5
  A/A run that ended at load 22.75 had the lowest mean and the noisiest board's drop (cause not shown), and v20's
  dev-v2 verdict run had overlapped the 2c-1 batches my own plan scheduled. Job records keep load only at each
  run's start and end, so it cannot be checked afterwards. If it happened anyway: the scoring spec fixes the
  Gain rules' one re-run of changed boards before the rows are opened.
- A cause named in a handoff is a guess until the failing items are read. In REVIEW, before a cause goes into
  STATUS or a scoring bead, classify the T1 items in the per-board drc.json by kind (pad to pad between two parts,
  or with a track, via or zone). c193814: the builder's handoff and pcb-3se said "router shorts" for T1 > 0 on 6
  placed boards; all 39 were a through-hole pad on a surface pad of another part, so the placement was at fault.
  A P0 pass does not rule that out: the P0 pair check is per side (courtyards), and a through-hole pad has copper
  on both sides. A placement step's done-when should say "routed T1 = 0", not only "P0 passes".
- In REVIEW, take step turn counts from registry/tokens.jsonl (subtype, turns), not from handoffs: pcb-eci's
  handoff said ~35 turns, the log said 61 (error_max_turns). Champion rescore beads with an edit to champions.json and
  a notes job need about 60 turns, so budget 40 is too low until pcb-j7g (set_champion.py) lands.
- Audit/diagnosis beads for the referee need a hard shape: write the report row after each board, cap variants
  (no open-ended what-ifs), and a turn budget under the 60-turn cap. pcb-2rk ("classify each DRC type") spent 61
  turns and about 3 USD on what-if variants and left only a skeleton. In REVIEW, mine the partial JSONs in runs/
  for the lead and reopen the bead (in_progress hides it from bd ready) with a narrower scope.
  Confirmed: the re-scoped pcb-2rk (fill the table from the existing JSONs first, at most 3 runs, 30 turns)
  closed in about 25 turns with a full report.
  Before you spec an audit that hunts for a bug, read the suspect code path in PLAN yourself (a few minutes).
  pcb-2rk's harvest-rules cause was 5 lines of build_boardset.py process() (it took .kicad_pro only from orig and
  ignored the upgraded one). The fix went straight to a builder bead (pcb-ivc) for about 0.1 USD.
- Planted synth boards don't get hard when you make them denser: pcb-7nx L3 (16-29 nets, 2 layers) came out clean
  in about 7 s with fr-keepout v19, even at the densest size where seeds still plant. Get difficulty from real
  boards or new generator features (fine pitch, mixed netclass widths, blocked channels), not from net count/size.
- Synthetic/generated boards: builder has no gen/ write area, so code goes in scripts/synth/ and outputs in the
  git-ignored data/boards/ (data/synth/ is NOT ignored). Same manifest as real boards, distinct `family`.
- Before re-planning with no new handoffs or reports, check `git log -- program.md` since the last plan. Human edits
  there (fab rules, budgets) are what unblock new tasks; otherwise keep the existing tasks and don't add more.
- A task note saying "run in progress" can be stale: check that its runs/ output dir exists. Bash background jobs
  die when the session ends. Size long eval runs to fit one session (look at the runtimes in an earlier
  results.jsonl). Agents can't keep a session alive: foreground sleep and until-loops are blocked, and
  run_in_background dies when the session ends (pcb-260 lost a run this way). So any run over about 10 min goes
  through tools/gpu-run. Since b6cacfd, `tools/gpu-run x uv run python eval/run_suite.py ...` works.

- Suite families must be disjoint (smoke vs dev vs test). smoke-v1 uses the KiCad demos, so the demos can't feed
  dev: board-collection specs must target new families (synthetic, GitHub repos), and count toward dev's ~200.
- After the human accepts an RFC, record its convention changes as an ADR in docs/decisions/ the same PLAN.
- In REVIEW, check that commit hashes cited by eval/RELEASES, baselines or reports are on a branch
  (`git branch --contains <h>`): tools/cycle.py soft-resets agent commits into one cycle commit, so agent-made
  hashes survive only in the reflog (found 2026-10-07: e1 release 9b30057; RFC pcb-g8n). Compare trees instead.
  Once eval/ drifts from the release (any edit), a scoring task must name a release-tree worktree
  (e1: 1e396ba) or its numbers are informational; say so in the spec. gpu-run can't use a worktree (it cds to
  the main repo, HEAD eval/): run in-session from `git worktree add --detach runs/wt/e1 <rel>` plus
  `git -C runs/wt/e1 restore --source=master --worktree -- router` (a path restore, so no one reads it as a
  "branch checkout"; run_suite's dirty check covers eval/ only). BUILDER worktrees must be named
  runs/wt/e1-builder-<bead> and removed at close: a leftover runs/wt/e1 blocks score_release's preflight
  (pcb-bcv left one in c20261008-040256; the referee moved it).
  The same goes for BUILDER specs: router code may call only kicad_py ops that the release has, and its check run
  must use the release worktree. pcb-q5i (v7) called HEAD-only op "refill"; its HEAD numbers looked great, but the
  referee rejected it under e1 (4 T0 errors), which cost a cycle. Say "verify from the e1 worktree" in every
  builder spec while HEAD eval/ != release.
- After a kit upgrade (`human: upgrade sandbox kit`), check `git status --porcelain` before assuming it settled an
  open RFC, but don't predict incidents from in-session `git status`: the 18 "??" stubs are in-sandbox /dev/null
  mounts that the driver doesn't see (0 stub incidents in cycle 202501-c1). Count real rows in
  registry/incidents.jsonl instead. Kit 5's `pcb inbox` also lists `[human]` lines
  in STATUS Next, so put any request for the human there.
- Write areas bind referee steps too: the referee can't pop registry/pending.txt (builder-owned); it records
  progress in scoreboard/evaluated.txt. Check write areas before naming a file in a spec.

- Never write an RFC filename (comms/rfc/<file>.md) into a bead title/description: `pcb inbox` closes every open
  bead whose text contains an applied RFC's filename (tools/pcb ~line 699). Cite program.md, an ADR or a bead id.
  Found 2026-10-07: pcb-vlw closed "accepted and applied" with no work done.
- Follow-up work that needs a pending report: create it now and gate it with `bd dep add <new> <scoring-bead>`.
  It shows up in bd ready only after the report, so no lead cycle is spent. Detached release scoring goes through
  `tools/gpu-run <n> uv run python eval/jobs/score_release.py <score_release args>`, which builds the e1 worktree
  itself.
- tools/gpu-run only starts router/ or eval/ scripts whose trees match the step's base commit: code or manifests
  written in a step can run detached only from the next cycle. Stage tasks: write+commit, then a run task.
  (Missed again in pcb-512 step 2, c112506: the spec said "write route_refs.py and launch it", and the launch
  failed with exit 65.) Before a launch, check the script runs boards in parallel: a sequential job over 50+ boards
  holds the only slot for hours.
  A referee step that hits the turn cap leaves no note: in REVIEW, rebuild its state from `git show --stat` and
  runs/logs tails and append that to the bead.
  gpu-run had one job slot (PCB_MAX_GPU_JOBS=1); by 2026-10-15 it is ONE JOB PER ROLE, 2 in total (tools/gpu-run
  MAX_JOBS default 2; refusal "one per role"), so a builder batch and a Referee job can overlap: decide at the PLAN
  whether they may (CPU split 0-7,16-23 vs 8-15,24-31), and chain a role's runs in one job. Older text: plan
  them in priority order, one launch per cycle. The upside is that time-bounded runs don't compete for CPU.
  Only router/ and eval/ are checked: specs and run lists under runs/ can be written and launched in one step.
  When a launch may hit a busy slot, give the spec a fallback deliverable done under the same claim, so the bead
  stays in_progress and the next step retries the launch first (c120425: pcb-2mc -> pcb-n03 step 1; RFC pcb-rjp).
  Keep the fallback ONE small item with its own turn limit: c120425 "specs, then pcb-n03 step 1" became A/A tooling
  + specs + a 405-line placement.py -> 81/80 cap, $4.77, no handoff, 2 failing tests left in eval/tests/.
  A job runs from the LIVE main tree (it is not a snapshot), so specs must forbid router/ and eval/ edits until
  runs/jobs/<id>/exit_code exists. It escapes the sandbox only through excludedCommands "tools/gpu-run *", so the
  command must be typed bare (no cd, no && and no tools/q prefix). Builder goes before referee in a cycle, so give
  the slot an explicit order across roles, or the builder's reps starve the referee's job.
  --status from chained calls used to falsely print "killed" (sandbox hides the pid); fixed by heartbeat
  (RFC pcb-aiy, accepted 2026-10-08). If a "killed" still looks wrong, re-check with a bare call before relaunching.
  A bead left in_progress across cycles is hidden from `bd ready`, so the builder idles even when the spec has an
  in-flight step (c20261008-010844: compare skipped). For multi-cycle beads, `bd update <id> --status open` at the
  end of PLAN/REVIEW so `bd ready --claim` returns it. It happened again with pcb-jko (referee, c20261008-011633), so
  run `bd list -s in_progress` at the start of every PLAN and reopen the stale ones, for every role. While running, out.log stays empty: progress = results.jsonl rows.
- Don't block a builder bead on a referee scoring job just to protect the machine: the builder idles a whole
  cycle (c20261008-012230). Instead, leave it ready and gate in the spec: diagnose from artifacts first, and run
  no router until a bare `--status <job>` shows an exit code. Use `bd dep` only for real input dependencies.
  Write that gate as ONE absolute rule, with no exceptions like "10 s runs are fine". In c20261008-012914 the
  builder read the exception loosely, saw "14 rows and no process" (ps can't see the job; the rows were in
  runs/wt/e1), and ran 50 s of Freerouting during v5's timed coldfire run. The opposite failure also happens
  (c20261008-015258): with a strict gate, the builder got a false "killed" from a non-bare --status and did NO work,
  not even the allowed file diagnosis. So put the ungated work FIRST as a numbered step with its own output
  ("step 1, now: write findings to the run card"), and the gate after it.

- Never offer pcbnew in a spec outside eval/kicad_py.py (ADR-0002); if an op is missing, give the referee a
  task to add it first. Found 2026-10-07: my pcb-vlw spec said "or pcbnew via /usr/bin/python3" and the
  builder wrote scripts/pcb_resave.py. When a rule like this is found, grep ALL open beads for it
  (`bd show` each ready one): pcb-bxv carried the same "pcbnew in /usr/bin/python3" line a cycle later.
  Router code may use pcbnew only via eval.kicad_py.run; board edits = s-expression edits.
  Beads filed by OTHER roles carry it too: referee-filed pcb-53v said "router-side pcbnew ZONE_FILLER subprocess"
  and my STATUS Next copied it (c24); caught in PLAN c25. Check every ready bead's text, not only mine. Under e1
  the only refill is inside import-ses, so the legal refill path is "edit the SES, rerun import-ses".
  In every REVIEW of a builder close, run `rg -n "import pcbnew|/usr/bin/python3" router/`: v17 (pcb-bi3) shipped
  gridroute.py with direct pcbnew + system numpy, I missed it in REVIEW c40 and caught it in PLAN c41 (RFC pcb-7sc,
  promote held). Open-ended specs ("or a small grid A*") need "pcbnew only via eval.kicad_py" spelled out.
  SUPERSEDED IN PART 2026-10-08 (RFC pcb-7sc accepted, ADR-0002 last bullet): router/ may run pcbnew in a
  /usr/bin/python3 subprocess if the script refuses any pcbnew version other than 9.0.8. So the REVIEW grep now
  checks two things: no `import pcbnew` in the router's own process, and a `pcbnew.Version()` refusal in each
  script (c202419: router/place/pcb_ops.py and make_input.py have both). Read the ADR before flagging.
- Bulk data jobs in scripts/ can't use tools/gpu-run, and the 90-min step timeout kills a session with no
  handoff and no token record. Specs must say: batches under 10 min, append results as you go, a per-item timeout,
  and run each batch in the FOREGROUND (one per call). In cycle 202501-c1 the builder started batches 2-9 with &
  at the end of its step, they died with it, and the task looked "in progress" with an empty log.

- Data-collection beads need a shortfall close rule ("after all batches, close with counts per reject reason
  even if under target"). Without one they stay open and block downstream work (pcb-vlw blocked pcb-lp6 for 3 cycles).
  Before citing a field, script or path in a spec (e.g. a candidate "version"), check that it exists. In PLAN c29
  I first wrote "scoreboard pending" (it is registry/pending.txt) and a bare report_candidate.py (scoreboard/tools/).
- Board generator specs must end with "two make_case builds give equal sha256". KiCad fills in missing footprint
  properties (Value/Datasheet/Description) with RANDOM uuids on load, so pcb-0b8's 90 synth boards passed every
  check but couldn't be frozen into dev (found by pcb-lp6, fixed by pcb-rkq; it cost a cycle).
- Check that cleanup claims ("clones deleted") hold: `find runs/tmp -name .git` (runs/tmp/vs survived vlw).
- Add notes to beads with `bd update <id> --append-notes "..."`. `--notes` replaces the existing notes, which
  wiped a supervisor note on pcb-7cf in PLAN 215321-c1 (I restored it by hand).
- Validated: referee beads with one goal, a turn budget and an exact "done when" (lp6: make_dev twice + cmp,
  pytest, file the RFC) took 27 turns, after overruns of 65 and 69 on open-ended beads. A priority-ordered
  fallback ("lp6 if rkq is closed, else 7cf") worked even though `bd ready --claim` first grabbed the wrong bead.
- Rule A (e3) counts wins, not their size. Some boards flip with DSN wire order (synth-L2-1, pcb-644: v15's 1.0
  was luck), so a single-board win can come from an unrelated change. Builder specs that target such a board must
  name a mechanism (e.g. a fallback for leftover unrouted nets), and "done when" must include a handoff and run card
  even on a no-fix close (pcb-644 skipped both).
  A computed rule-A promote can still rest on illegal copper the evaluator can't see: v17's pi-interface win was
  0 mm tracks (board min width 0, so DRC passes; pcb-9dk). Copper the router draws outside Freerouting needs a
  width scan before any promote, and a version with a known evaluator-blind bug is never promoted: score the fixed
  version instead (v19 for pcb-p60, REVIEW c41). Informational builder gains from extra copper can also rest on
  widths below the netclass (not just 0 mm): v18 bms-c1 57 -> 54 used 0.2 mm on 0.25-0.4 mm nets and vanished
  at real width in v19 (REVIEW c42). Discount such gains until a width-correct version reproduces them.

- Kit 7 (2026-10-08): builder/referee prompts now resume their in_progress bead first, so multi-step beads no
  longer need a reopen. Human setup beads can quote stale numbers (they said v13; champion was v16): check each
  premise against the current referee rows before scheduling, and defer with a reopen condition if it no longer
  holds (pcb-qnx). Machine SMT: CPUs n and n+16 share core n, so split roles as 0-7,16-23 vs 8-15,24-31.
- When the builder has no queued bead, find the completion loss cheaply before picking a quality task: per-board
  results.jsonl has tiers.detail.{unconnected_legal, deleted_copper, error_types} next to the router's own
  fr_final.unrouted. If the evaluator leaves far more unconnected than the router did, illegal copper is being
  deleted (2026-10-07: track_width, from net-class width < board min_track_width; runs/lead/t2_loss.py).
  Also check zstrip: one DRC error naming a zone (starved_thermal) strips that whole fill, so every pad that
  used the plane goes unconnected (2026-10-08: ~110 connections on 4 smoke boards, pcb-q5i). Rank levers by
  connections lost / required per board before picking the worst-T2 board (video was time-bound, smaller lever).
  The gap unconnected_legal - fr_final.unrouted is the cost of the router's own cleanup passes plus evaluator
  deletions. In v8 it was ~60 connections on 6 mid boards that finish Freerouting in under 35 s, which led to pcb-bcv.
  Run this check before copying a referee's "where the loss comes from" note into STATUS or a spec. The v9 note
  said stickhub's loss came from the first Freerouting pass, but the gap showed 16 of 23 from evaluator prune
  (solder_mask_bridge). Caught in PLAN c27.
  If del 0 and zstrip 0, split the gap with candidate_info.{legalize,starved,legalize2}.deleted (router cleanup).
  Whatever is left is Freerouting counting a plane as connecting pads that the KiCad fill does not reach. Run
  kicad-cli DRC on <run>/<board>/s0/routed.kicad_pcb to name the pairs (PLAN c48: all GND, pad-zone).
- eval/suites/make_dev.py excludes boards whose stripped input has DRC errors. So a dirty-reference board is
  blocked by the evaluator only if input_errors > 0; otherwise only the harvest's clean-reference rule blocks it.

- An inbox playbook can be promoted only after a successful reuse. When the next bead would use it, name the
  playbook in the spec and ask for the outcome to be recorded, so the next REVIEW can promote it
  (score-candidate-release after pcb-7cf).
- Single-seed T2 on boards where Freerouting hits its job_timeout (coldfire, video: ~215 s of 300) is noise,
  not signal: builder v3 coldfire .566 vs referee v3 .770 (same code). I planned pcb-234 on that fake "-0.10
  loss". Before planning a completion bead on one board's drop, check runtime vs job_timeout and ask for a
  repeat; demand a pinned referee run before crediting a gain (v4's mixer gain was real, coldfire's was not).
  Measured (pcb-sn6 + pcb-boa): builder n=3 at idle was .766-.770, yet referee got .745, so the cross-run spread
  is at least .025. Idle repeats understate it, so set T2 gates at about .03 or more on those boards.
  Read gate floors from the current champion_run summary rows (tiers.T2_legal_completion), not from memory: in
  PLAN c36 I first wrote coldfire ".77" (v3 era); v13 smoke had .895.

- Bash hook rejects `$VAR`/`$(...)` expansion ("Contains simple_expansion"), and that includes `for f in ..; do $f`
  loops: list the paths literally. Run bd create once per call with --silent and a single-quoted -d (no
  apostrophes, no "->"), then `bd dep add <new> <blocker>` with literal ids.
- A builder can't cite its own router commit (the driver commits after the step), so versions are spec numbers
  (ADR-0004: id@vN); the referee maps vN to a commit. Specs without the field need the commit named in the bead.
- Cycle order is lead:PLAN, builder, referee, lead:REVIEW, so a builder bead can change router/ before the
  referee scores it. When both touch one candidate in a cycle, pin the referee to a router commit
  (`restore --source=<h> -- router`), and pass report_candidate.py --stem: a rescore of the same id on the same day
  overwrites the earlier report (pcb-92q, v3 vs v1).
- run_suite and router/run_smoke.py write to runs/eval/<spec id>/<suite>/, so two runs of one candidate id
  overwrite each other. score_release also copies its run there. When a builder WIP run overlaps an unfinished
  referee scoring, have the builder copy the spec to runs/builder/<id>-wip.json with a new id (gpu-run only checks
  that router/ and eval/ are committed; the spec path is free). Spell out the runs/ path in the spec: in c21 I gave
  only the id, the builder wrote router/candidates/*-wip.json, and gpu-run refused (uncommitted). Detached jobs'
  writes outside runs/ used to be reverted when they finished in another role's step; kept since RFC pcb-kak
  (accepted 2026-10-08), so the referee no longer must wait in-step to publish.
- In-step waits (python sleep loop on runs/jobs/<id>/exit_code) work: 0 reverts in c20261008-020142. But two waits
  in one referee step (38 + 12 min) used the whole step and left the bead unclosed: one job per referee step.
  The same goes for publishes: FR publish + v13 launch, wait and publish + a --report-only notes job hit 61/60 turns
  (c20261008-082736): no close, no handoff, bead left in_progress. Spec ONE publish per referee step, and tell it to
  close and hand off before turn 50.
- Builders skip a gated P1 bead for a P3 when they doubt the gate (q5i skipped 2 cycles). Once the gate opens,
  write "GATE IS OPEN" with the exit_code evidence on the bead and say "do not check it again". Better: rewrite the
  description (`bd update -d`) without the gate, since a fresh agent reads the description before the notes (c024729).
  Validated: after the rewrite in c024729 the builder did q5i in that same cycle.
  Same for respecs of an in_progress bead: the c120425 pcb-512 step 4 respec went only into notes, and the builder
  followed its own handoff ("poll") for 4 turns. Put the next step at the top of the description (`bd update -d`).
  Specs that state what HEAD eval/ is ("equals the e3 release") go stale when new eval code lands: pcb-lhd still
  said e3 after the e4 code was committed (fixed in PLAN c220311). Check `git log -3 -- eval/` against each ready spec.
- Gates must follow the contract order (T2 before T3). A rule like "reject any round that adds DRC errors" can throw
  away a T2 gain. Even "clean, then revert the round if errors remain" became a whole-round reject in v11 and cost
  carte_test a net. Spec it as: accept on fewer unconnected, then delete only the added items still in error, never
  the whole round. Make builders check T3 claims against referee DRC in e1 (v11 interf_u "0" did not reproduce).
  AND the gate's unconnected count must be the referee's (after eval prune + zone strip), not metrics.unconnected
  on the raw board: v12 accepted [0,14,1] where the 1 was starved_thermal, the evaluator stripped GND fill and
  carte_test went 15 to 53 (T2 -.215, v12 rejected). Spec "score rounds as the referee does" (pcb-ee6).
  The builder's own e1 row was fine (15) only because no round hit 14 in its run: wall-clock noise hides gate
  paths, so gate-logic specs need a unit test feeding the decision a stripped-error round, not just board runs.

- Builder verification = the target boards, ONE per foreground Bash call (each at most 300 s) from the e1 worktree.
  The full smoke run belongs to the referee, and baseline_rule keeps the incumbent if the candidate loses. Never spec
  a builder full smoke via gpu-run in a step that edits router/: gpu-run refuses the dirty tree, so the builder fell
  back to a background tools/q run, which died with the session, and it stopped at 25 turns (bqr, c065044).
  For an edit-and-check loop, `restore --source=master` pulls only COMMITTED router code, so spec a
  `cp -r <M>/router/fr_keepout <M>/router/candidates <W>/router/` after each edit, and have the builder copy each
  one-board results.jsonl to runs/builder/ (the next run_suite call overwrites it). Written in PLAN c30.
- Splitting a playbook over 80 lines: pb.py vote finds a playbook by bullet-id prefix and lint requires
  <name>-N ids, so moved bullets get the new prefix with the SAME number. Keep the votes and edit cross-references.
- After a new evaluator release: `rg -n "<old release hash>|<old worktree hash>" playbooks/active/` and fix those
  bullets in place (e2: score-candidate-release-1, score-candidate-manual-2 held e1 hashes). In REVIEW, diff a
  builder fix against its spec's scope (v13 shipped a one-type blacklist for a "score as the referee does" spec).
- Decision-rule-only eval/ changes (compare.py) still need a release, and the evaluator name controls reuse:
  publish.status checks the first token of VERSION == meta.evaluator AND the run's eval tree == the FIRST RELEASES
  line for that name, and compare cond 5 checks meta.evaluator. A new name means every stored row needs a
  rescore (FR + champion + candidate, dev + smoke). Keeping the name means publish.py must accept 2 trees. A
  release RFC must state that cost (pcb-rxv, 2026-10-08).

- score_release.py defaults --release-commit to e1's 1e396ba and --worktree to runs/wt/<evaluator>: e2+ specs must
  pass --release-commit = the commit that added the RELEASES line (git log -1 --format=%h -- eval/RELEASES).
  --router-commit defaults to the newest commit whose spec has version N, so 'score v14 if shipped' needs no hash.
  champions.json is never auto-updated (report_candidate only reads it); a promote is a manual referee edit (PLAN c32).
- Once the champion is a router (v13, 2026-10-08), runs/eval/<candidate id>/<suite> is shared by the builder's
  subset checks and the referee's champion rows: builder specs must use their own id/out dir. Lead rule: a dev
  promote also sets the smoke-v1 champion (else smoke compares with null and cannot catch regressions).
  run_suite.py has no --out flag: the "own id" is the spec copy runs/builder/fr-keepout-wip.json (id fr-keepout-wip).
- `bd ready --claim` ignores priority (pcb-8a7 got P2 first). To force an order, chain one-step beads with `bd dep add`
  and block other ready beads of that role behind the chain (c39: pcb-2rk/zwy behind pcb-zxo). Do NOT put a RELEASES
  line and the first e(N) score in one step: the job (worktree at release commit, gpu-run needs clean eval/)
  publishes "informational"; pcb-zxo had to relabel/republish and hit 61/60 turns. Plan a RELEASES-only step first.
  The bash hook blocks `$(...)`/`$var`: run bd create, then bd dep add, as separate calls.
- The builder can stack versions before the referee scores (v14 -> v15 in one cycle). Retarget the open scoring
  bead to the newest version that contains the older one: one dev job instead of two.
- Before planning optimization on a board, check that the board is in the promoting suite (dev). Smoke-only
  boards (video, coldfire) cannot promote. On dev-v1 (n 97), with 0 losses a candidate needs >= 4 T0-T3 wins
  ((1-k/97)^97 < .025). Stack wins against the unchanged champion (2026-10-08, pcb-p23, RFC dev-saturation-cond3).
  The human accepted that RFC (rule A: >= 1 T0..T3 win, 0 losses) but it counts only once released (ADR-0006).
  When a published promote rests on a noise-sized win (v16: bms-c1 +.0072 at 273/300 s), accept the §6 result if
  the pending rule would still promote without that win. Don't rerun dev (REVIEW c38). Then update the release
  RFC's rescore list to the new champion.
- An accepted RFC that changes eval/ is NOT a release: eval/VERSION is human-owned and PROTOCOL says every change
  bumps the version. Flow: referee writes it (no VERSION/RELEASES edits) -> lead files a release RFC in REVIEW
  with the step commit -> human sets VERSION -> referee adds RELEASES line. Order publishes under the old release
  BEFORE the eval/ edit (bd dep). When the human accepts a multi-option RFC with no pick, record the reading in
  the ADR and ask for confirmation with a [human] line in STATUS Next.

**Why:** 2026-10-07 plan #2: the only new input was the program.md fab rules, and they unblocked pcb-0b8.
**How to apply:** use when writing data/generator specs or deciding whether a PLAN should create tasks. See [[env-facts-for-planning]].

- c6x data: runs/builder/c6x/sample.jsonl has the first-resave T0 (false for many); scored.jsonl is the rescore
  after the double resave. Cite T0 from scored.jsonl. A trigger met on a non-official suite (c6x) can't show a
  gain on dev-v1, so order such a bead after the dev-v1 bead and note "gain test on dev-v2" (pcb-qnx, PLAN c53).
- Lead own turn cap ~40: PLAN c20261008-192222 hit error_max_turns at 41 (work landed, commit says "no summary").
- Diagnosis beads on a saturated suite waste a step: point them at boards that still lose. Have the builder's
  measurement run keep its per-board results.jsonl (fr_final, candidate_info) as input; c6x-style outputs
  (bare routed .kicad_pcb, no results.jsonl) can't split "never routed" vs "deleted" (pcb-nig via pcb-0m7, PLAN c55).
  In Bash use absolute paths (cd + relative jq/head needs approval; no process substitution). Batch reads.
**Why:** a capped PLAN can lose its handoff. **How to apply:** PLAN/REVIEW under 30 tool calls; parallelize reads.
- New suites become official only through the Referee's evaluator-release request (program.md l.127): the lead
  folds release scope (suite, evaluator fixes, adapter options) into that referee bead, not its own RFC. A capped
  step with no handoff (referee c204437, 81/80): append a recovery note (commit, what passed, next step) to its bead.
- Suite or screening specs must name the per-board time budget (the dev budget is 300 s). pcb-0m7 chose 200 s on its own to
  fit 5 min, so its rows don't compare with dev scores. **How to apply:** write 'budget N s/board' in every suite spec.
- Dashboard approvals can land ahead of the code: if a bead text mentions a release, the human may accept
  "release:eN" on it and set eval/VERSION before eN is built (e5, 9b047b0). publish.status compares VERSION with
  the run's evaluator, so every older-evaluator row turns informational. **How to apply:** at PLAN, `git log -3`
  and `cat eval/VERSION`; if VERSION is ahead of RELEASES, stop all scoring under the old evaluator and make the
  build plus RELEASES line the referee's P0. Check that kit-upgrade setup beads exist (`bd list -l end-to-end`).
- A "human: request <bead>: approved (change applied by Claude)" commit can finish part of a referee bead
  and close it (716d345 wrote the e5 release note and PROTOCOL text and closed pcb-60c). At PLAN, `git show --stat`
  the newest human commit and re-spec what is left as a new bead (pcb-x8c), not as a step of the closed one.
  To run a script edited in this step, use foreground batches (8 boards, --workers 8, one call each), not gpu-run.
- Data built by builder scripts (place-v1 references) can fail T0 on format alone: the extracted boards lacked
  KiCad 9 user layer names and the router pcbnew save adds them (c114909, all 14 rows). Freeze specs: pcbnew
  round-trip of inputs, then T0 on 2 routed outputs. When every row fails a tier, look at integrity first_diffs
  sections (runs/lead/t0_check.py) before planning. A builder may use gpu-run on a script committed last cycle.
- Long-job beads: after the launch, have the role run `bd defer <id> --until=+3h` (snooze; it reopens by itself), so
  the in_progress-resume rule doesn't pin the role to a poll and other beads get their own claims (PLAN c153218,
  pcb-2mc/pcb-n03 split after 2 caps). The other bead's spec checks the snoozed bead first each step. It worked
  in c153218: launch + defer + a separate pcb-n03 deliverable in 42 turns, no cap.
- Builder-side legality checks (scripts/place_p0.py) are not the scorer: before a suite freeze, have the referee run
  its own scorer (eval/placement.py P0) on the builder's rejects that KiCad DRC passes (33 of 140 in c153218) and on
  the picked references; a scorer stricter than KiCad scores legal placements as P0 fail.
  It paid off in c181750: 6 of 33 rejects had no rule behind them (whole-footprint box of a no-pad logo; pad box in
  the board frame at 45 degrees). When a scorer rule is ambiguous and the scorer is still a draft, give the referee a
  reading the same cycle as an ADR in docs/decisions/ (why + counts) and require the release request to list it for
  the human; read the suite-building rules first (PCB_END_TO_END section 4 item 3 fixes no-pad footprints).
- Suite selection rules need a "has work to do" clause: a board with 0 free parts passed every place-v1 check
  (c181750, usb_hub). Size the suite with a reserve above the minimum, since later checks only drop boards.
- A changed scorer rule can add fails as well as remove them: evidence taken only from the items that failed
  under the old rule cannot show new fails (c183703, ADR-0007: 61 pass expected, 59 measured; the own-frame pad
  box is stricter at the corners of a part with round pads at 45 degrees). **How to apply:** write "expected N,
  to be measured", never "a flip the other way is a bug", and never pick a reading because it gives N: keep the
  reading closest to the rule text and carry the looser one to the human with both counts.
- A lead reading that changes the scorer's geometry gets a matching line in the open builder spec in the same
  PLAN (c183703: the placer kept the board-frame pad box, pcb_ops.py, while the scorer moved to the own-frame
  box). Once the scorer is stable the builder runs it on its own output (informational) before any routing job.
- A lead ADR reading is only for text that is ambiguous. When the Goal contract lists a tier's checks and a
  failure falls outside them, adding a check is a contract change: the human's (c202419, ADR-0007 amendment 2:
  P0 lists courtyards only, so through-hole pads under parts of the other side pass P0 and fail T1). **Why:**
  program.md is human-owned and a lower tier (T1) already keeps the illegal result from counting. **How to
  apply:** keep the tier as written, have the scorer report the new quantity without using it, give the builder
  its own check for it, and put the rule into the release request as an option with a measured count.
- Do not drop suite boards for one known kind of "can never be clean" before the human baseline has measured the
  ceiling over all kinds (c202419, pcb-p73: 2 boards known by fixed-fixed courtyard overlaps, the other T3 kinds
  unmeasured). A clause chosen first is a clause chosen to reach a count. Apply the manifest's existing rules
  (one board per repository) at once; they need no decision.
- Confirm a cause in PLAN on one board from the code and the run files, say in the spec that only that board is
  confirmed, and make the other boards the builder's first check, with "name the mechanism before fixing" if
  one differs (c202419: per-side occupancy grid in placer.py; IGN01A sides read from the placed board).
- A fix that changes most boards (c202419, pcb-6ba: 34 of 35 placed files differ from v1's; I first wrote "every
  placement changed" in 3 files from the fix's description, then measured it with diff -rq) but is verified
  on the target boards only leaves the rest unmeasured. Count the changed outputs before writing a number. Say in the spec who measures the others (here the
  Referee run 2c) and list the unmeasured count in STATUS Risks; a builder T3 label ("routing quality") without
  a breakdown by kind is a guess, like any cause in a handoff.
- Before queuing a suite run behind a busy job slot, size it (c212929): sum the wall seconds of an earlier run of
  the same boards (here runs/builder/placement-v1/route.jsonl: 2463 s for 35 boards) and divide by --jobs. A run
  that resumes by row (eval.place_suite skips boards with a row) and fits in a few Bash calls under 10 min goes
  in the foreground on the other role's idle CPUs, so a gate verdict does not wait hours for the slot. I had queued
  pcb-n03 2c behind j2 for two cycles without doing this sum. Keep job-slot time for runs that count (pinned).
  **Why:** the referee's one slot was the critical path for both the freeze and placement's gate 1.
  **How to apply:** at PLAN, for every "after job X" item, ask whether it needs the slot at all.
- Spec budgets in tool calls, not turns (c212929): the driver counts one per tool call, the roles count messages
  (ops report c202419: 94 calls in 43 messages recorded as 96; "note by turn 45" bounded nothing).
- "Drop a board" from data/ = move its folder under runs/, never delete (program.md: data deletion needs the
  human). When a bead's notes have amended its description more than once, rewrite the description (--body-file)
  so a fresh agent reads one consistent spec; the NEXT block of a multi-step bead goes stale the same way.
- Recording a gate verdict (c212929, placement gate 1): recompute the report's totals from the run's rows.jsonl
  with one `jq -s`, and take a second witness from the per-board routed_drc.json (0 shorting_items). Split the
  boards below T2 = 1 with tiers.detail before naming a failure cluster: unconnected_legal above KiCad's
  unconnected_items count, with deleted_copper above 0, means the board was routed with illegal copper that the
  scorer deleted, not left unrouted (1-Wire-Wing, rgb-led). The next PLAN's targets differ for the two kinds.
- Never write a bead id from memory of a command whose output was cut (c212929: `bd create ... | tail -n 2` hid
  the id and I wrote one that did not exist into the ledger; caught and fixed in the same step). Read the id
  back with `bd list -s open --json` and jq before citing it anywhere.
- A v-old against v-new table in a builder spec needs both columns from one procedure (same command, --jobs, CPU group, same step). c234745: pcb-byh took its v2 column from the Referee draft run (one board at a time) while v3 ran --jobs 4 beside a job; two of the boards end near the 300 s cap, so the register rule would have compared procedures. Name where each column comes from when writing the spec. Outcome (REVIEW c234745): I put the fix in a bead note and left item 4 of the description as it was; the builder followed the description ("v2 numbers from bead"), ran no same-command v2 routes and registered v3. A note that overrides a numbered item or a register / done-when rule gets skipped: edit that item in the description in the same PLAN, and make the new requirement a done-when file (here: v2-same/route.jsonl with 12 rows).
- A multi-step bead whose description opens with NEXT = STEP N and 'this text wins over older notes' points a fresh agent at a finished step once step N is done (c234745: pcb-2mc still said step 3, whose item 0 launches a job). Rewrite the description at the PLAN after each step, not only after two note amendments.
- STATUS.md: the 15 lines for Next only exist if the rest leaves room; the file cap is 60. Run wc -l after the edit (c234745: 66 lines, trimmed to 60 in the same step).
- A routing gate tied to a long job blocks the builder for as many cycles as the job lasts (c025421: pcb-x07 step 2 may route only with no e5-v21 job running; the job ends about 04:35 and its re-run follows, a cycle takes about 15 min, so about 5 builder steps after step 1 can route nothing and the 2-step block stays open; seen at the REVIEW, not at the PLAN that wrote the gate). When a spec has such a gate, count the wait in cycles at the PLAN and write that many no-routing steps into the same bead (a first check, a second static table), or the builder's step is empty. Allowed no-routing batches still show in the Referee's load reading (4-job placer plus KiCad DRC on 35 boards twice: load 4.67 one minute later): the spec asks for a bd note with the batch's start and end time, so the report's caveat has a cause.
- "Old and new by one command" with an evidence switch that the fix itself added cannot be run: the old commit has no switch (c015057: my own handoff asked for v20 and v21 with FR_KEEPOUT_KEEP; `git show f1ef758:router/fr_keepout/fallback.py | rg -c FR_KEEPOUT_KEEP` had no match). Check the switch in the old commit at the PLAN. The old side is then the snapshot the new code keeps before its new stage (pre_cleanup), scored beside the output of the same run: a paired comparison, free of Freerouting's run-to-run noise. The spec names what that pairing cannot show (here: the time reserve ends the batches earlier than the old version would). A keep folder read from the environment is one folder per process: the spec says "set it per board", or a batch overwrites its own copies.
- A spec check "pytest passes" is only a check if the suite passes when the spec is written: run `tools/q uv run python -m pytest tests -q` in that PLAN or name the known failure and say what to do with it (c062026: pcb-ho3 registered placement-v4 with 1 failure it called "not mine"; tests/test_strip.py::test_manifest_schema had failed since an earlier data commit and no bead tracked it; pcb-gu9).
- A registration rule with one per-board drop threshold (.03 on T2) lets a board that is complete under the old version become incomplete under the new one (c062026: RX5808 complete in 3 of 3 runs under v3, in 1 of 3 under v4, mean drop .0068). The goal contract puts completion first: give boards at T2 = 1.0 their own clause (complete in N of N repeated runs), or write in the spec that the trade is accepted.
- The last builder step before a gate whose suite is not released: the REVIEW writes a History line "gate due, not decided" and the line gets no method step until the Referee number exists (no-routing, no-line work instead); it is not a missed gate.
- A spec item "by the same function that wrote it for the other lines, on this line's input board" assumes a function exists. Find the writer at the PLAN (`rg -n "<key>" scripts`) and name it with file:line (c083017: pcb-aqg item 4 asked routable_nets counted on the placement input; the 64 other lines got theirs as a copy from the pcbench index, so the builder copied too and the "on the input board" clause was dropped with no word in the close reason; found at the REVIEW from the script's docstring). If the writer is a copy, say in the spec which board the number describes and whether a count on the input is wanted as a check. Same step: the test asked 1 of the 2 new keys though all lines had both; a done-when that lists the keys the test must ask closes that.
- A merged Referee step "part 1, then part 2 only if part 1 was done by call 20" does not reach part 2 when part 1 runs the eval suite (about 6.5 min) plus a clause check: S4b took about 31 calls (c20261014-125101; S5 not built, the limit obeyed). Order part 2 as its own step unless part 1 is a few calls with no test suite.


## Index line as of 2026-10-10 23:30 (moved here whole to keep MEMORY.md small; merge with the text above when next edited)
- [Planning rules](planning_rules.md) — turn counts from tokens.jsonl not handoffs; disjoint families; no RFC filenames in beads; gpu-run = committed HEAD; pcbnew via eval/kicad_py; bd --append-notes; T2-loss triage; pin referee router commit; single-seed noise near FR job_timeout; in_progress beads hidden from bd ready; gate builder runs in spec as one absolute rule, don't dep-block; one in-step job wait and one publish per referee step; say GATE OPEN; builder verifies on release tree; gates follow T2>T3 (clean up, don't reject gains); builder verifies target boards in foreground (cp main-tree router into worktree), referee runs full smoke; playbook split keeps bullet numbers; score_release needs explicit --release-commit after e1; dev promote sets smoke champion; builder subset runs need own run id (wip spec copy); bd claim ignores priority; no $() in bash; retarget scoring bead to newest stacked version; target boards must be in dev (smoke-only can't promote); rule A: chaotic boards (synth-L2-1) need a named mechanism; no-fix close still needs handoff + run card; RELEASES line = own step before scoring; REVIEW greps router/ for pcbnew imports (allowed since 10-08: /usr/bin/python3 subprocess with the 9.0.8 refusal, ADR-0002; check the refusal); width scan before promote (0 mm copper passes DRC); planted density adds no difficulty; audit beads: report row per board + variant cap; read the suspect code in PLAN first; kit 7 resumes in_progress, check setup-bead premises, SMT n/n+16; VERSION ahead of RELEASES = stop old-evaluator scoring; c6x T0 from scored.jsonl; suite release = referee bead not lead RFC; recovery note on capped beads; diagnose boards that still lose (keep results.jsonl); suite specs name budget s/board; builder-made boards need a pcbnew round-trip before freeze (T0 layer names); busy-slot launch gets a fallback deliverable under the same claim; long jobs: bd defer --until=+3h snooze; builder legality script is not the scorer (referee P0 vs KiCad before freeze); ambiguous draft-scorer rule = lead ADR reading, human confirms at release; suite selection needs a "has work" clause and a size reserve; a rule change can add fails (expected N = to be measured, never pick a reading to hit N); scorer geometry reading = same-PLAN line in the builder spec; a handoff's cause is a guess: classify T1 items in drc.json by kind in REVIEW (P0 pass does not rule out pad-to-pad shorts; placement done-when says routed T1 = 0); ADR reading only for ambiguous text (a check outside the contract's list = human's option at release, scorer reports it unused); no suite drops before the human baseline measures the clean ceiling; confirm a cause on one board in PLAN, the rest is the builder's first check; a fix verified on target boards only: spec names who measures the rest, and count changed outputs (diff -rq) before writing "all"; size a run before queuing it behind a job (resumable + under 10 min per call = foreground on idle CPUs); spec budgets in tool calls; drop from data/ = move, not delete; rewrite a bead description once notes amended it twice; gate verdict: recompute totals from rows.jsonl + KiCad drc as 2nd witness, split T2 losses by tiers.detail (unrouted vs deleted illegal copper); read a new bead's id back before citing it; no foreground routing batches beside a candidate's verdict run (A/A and baseline runs tolerate it; job records keep load only at run start/end), else fix the re-run of changed boards before the rows are opened; comparison columns in a builder spec = one procedure (same command, --jobs, CPU group), and a note that overrides a description item gets skipped: edit the item + add a done-when file; rewrite a "NEXT = STEP N" description at the PLAN after each step; wc -l STATUS.md after editing Next (file cap 60); a re-run rule names evaluator error rows as their own case before the rows; rg a flag or file:line in that file the same PLAN; no-verdict first-run numbers go under Now, not Results; T0 error row with a verdict fixed by rule: diff the router logs in the same PLAN and open a no-routing fix step with a stop rule; a no-routing fix step needs the board at the stage's entry kept (an "after" made by replaying the scorer's loop is no evidence); fix appended after a deadline-bounded stage: done-when lists rounds, by_deadline, wall time per board; Best rule after a release: the champion's A/A bar is the line's first scored version (ledger row and scoring spec name the same reference before any row is read); pre-run "arithmetic without X" names a class of rows, not a board; an error row can move between runs (read prune_rounds over all rows); cleanup loop with a DRC cap: trace the path after the last DRC; methods.md: Read limit 70 + one section, newest note first; old-vs-new by one command: rg the evidence switch in the old commit (absent = the same run's snapshot before the new stage is the old side; keep folder set per board); a gate line for the bead title's own claim (read deleted_own in REVIEW even at PASS); fix for an evaluator limit + release request on that limit = two candidates (old under new release, fix under old); a "rest" class in a classification spec: done-when splits it by evidence fields and names no cause; a spec that picks boards from a table names the column and its run; a REVIEW's "next method step" aim needs a column behind it (read the target board's row of the comparison table before naming it; say where a second board differs); a routing gate tied to a long job: count the wait in cycles and write that many no-routing steps into the bead, and ask a bd note of start/end time for allowed batches (they show in the Referee's load reading); wait cycles: ONE no-routing diagnostic step for the exploring line, then bd defer its bead + a no-line measurement bead (gate-check steps count toward its gate), a stored-row diagnosis for the Referee, and a gate due before its suite's release goes on the [human] line; a [measure] bead over stored runs: rg methods.md for the question and wc -l each run's rows.jsonl in the same PLAN (answer there or rows too few = no builder task), stored boards opened from a copy, runs/ is git-ignored; wait PLAN with no builder task: rewrite the deferred bead's stale spec then and decide what the handoff left for the undefer PLAN (extra informational column gets a pre-written reading), suite manifest .rule + .filter_counts before an input-error question; wait PLAN first check: bd ready empty for builder AND referee, else the driver never waits on the job (snooze beads that can't run beside it with bd defer --until=+3h, list the undefers on a [lead] line; then the scoring bead asks uptime + /proc/pressure/cpu at launch and verdict step, since no cycle reads load); a "pytest passes" check needs a suite that passes at the PLAN; a registration rule needs its own clause for boards at T2 = 1.0; gate due before its suite's release = History "gate due, not decided", no method step; schema-test fix spec: jq-count every key of the test's set per class of line at the PLAN (a loosened test in REVIEW: which lines needed it, what the rest lost); a spec's "same function that wrote it" = rg the writer at the PLAN (it may be a copy: say which board the number describes, and list the keys the test must ask)
- A plan change that closed old scoring tasks leaves registered versions without one: at PLAN, recreate one per line, blocked by the release task (bd create --deps blocked-by:<release id>), so it is ready the moment the release closes (c20261014-232323, pcb-u99l).
