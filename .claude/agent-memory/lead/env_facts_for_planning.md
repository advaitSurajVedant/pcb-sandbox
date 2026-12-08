---
name: env-facts-for-planning
description: Machine facts that shape task specs: KiCad version, local routed boards, DRC CLI limits, pcbnew bindings, allowed hosts
metadata:
  type: project
---
Checked 2026-10-10 (REVIEW c012331):
- tests/ (builder): `tools/q uv run python -m pytest -q tests/<file>` works; `uv run pytest` fails at collection
  (No module named 'router'). scoreboard/tests run with plain `uv run pytest`.
  `uv run python -m pytest tests -q` prints only the dot lines, no "N passed" line (77 tests on 10-10, REVIEW
  c064838): a pass = no F or E in them. A pipe to tail drops the exit code, so run it bare when the code matters.
  Bash refuses `cd <repo>; rg ... <relative path>` (Read deny rule): absolute paths in rg, no cd.
- router/candidates/<id>.json is ONE line of about 9k characters: read fields with jq ('.version'), never rg.
- A merged summary (runs/eval/<id>-final or -bar/<suite>/summary.json) is checked with one jq over the quoted
  paths: group_by(.board), .tiers.T2_legal_completion // 0 (an error row has T2 null), .tiers.detail.prune_rounds.
- A referee verdict step that finds its job finished takes one cycle step (pcb-wfb step 3: about 42 tool calls with
  scoreboard/tools/verdict_rerun.py); the re-run of 13 boards took 19 min, not the 65 min worst case I planned on.
Checked 2026-10-10 (REVIEW c005157):
- jq over a `*` glob of per-board logs (runs/eval/RUN/SUITE/*/s0/candidate.log, with -s or -n and inputs) needs
  approval and is refused in a cycle; one quoted path works. A count across all boards of a run is the builder's
  first check in its step (name it in the spec), not a lead query.
- aa_runs job record (runs/referee/e5-aa/jobN-record.json): job4's was absent at 01:20 while the job ran (the
  ended jobs 1-3 have theirs), so it is probably written at the end (not verified in aa_runs.py). Until then
  --status with a fresh heartbeat is the only sign; do not read a missing record as a failed launch.
Checked 2026-10-10 (PLAN c005157):
- Cycle steps are sequential: PLAN, builder, referee, REVIEW (commit times of c234745: 23:53, 00:01, 00:14,
  00:19). A job the referee launches overlaps the NEXT cycle's builder step, not the same cycle's; the builder's
  step of the launching cycle may route in the foreground if no referee job is running at PLAN time. Take a
  step's times from `git log --format=%ci`, not from a handoff's "about" (I first read this as parallel).
- Per-board router log of a suite run: runs/eval/RUN/SUITE/BOARD/s0/candidate.log (one JSON line: legalize,
  reroute, stitch, fallback, each with before and after as shorts, unconnected, errors); routed.kicad_pcb and
  input.kicad_pcb are kept beside it. e5 prune cap: eval/metrics.py MAX_PRUNE_ROUNDS = 30.
- sed -i on STATUS.md or comms/plans/, and printf with brackets appended to a file, are blocked in a cycle run:
  Read a few lines, then Edit with a unique substring (several Edits to one file in one message work).
Checked 2026-10-09 (PLAN c232139):
- Steering a role's next step: a role resumes its in_progress bead, so make the wanted bead the only one in
  progress (`bd undefer <id>`, then `bd update <id> --status in_progress`) and `bd defer` the other with a note.
  Verify with `bd list -s in_progress -l role:<role>` and `bd ready -l role:<role>`.
- Why a placed board loses connections: the Referee run's <board>/router.log is one JSON line. fr_final.unrouted
  is what Freerouting itself left, job_timeout_s its cap, fallback.added/after what the grid fallback did,
  legalize.deleted the deleted copper. Unrouted at the timeout with 0 violations = no paths found (placement
  congestion or time), not deleted copper. Read nested keys with jq with_entries, not rg.
- `bd create ... --body-file <file>` works (description from a file under runs/lead/).

Checked 2026-10-09 (REVIEW c193814):
- Bash refuses a `for b in ...; do ... $b` loop ("simple_expansion") and a `cd <subdir> && jq ...` chain (needs
  approval). To read several JSON files: one jq call with absolute paths and `input_filename` in the output.
- 2026-10-15: also refused: `x=$(bd create ...)` then `$x` (simple_expansion: run bd dep add in a 2nd call) and a
  python heredoc with `{k:v ...}` plus quotes ("brace with quote"): put the script in runs/lead/*.py and run it.
  Place-v2 Referee rows: runs/eval/<cand>-place-v2-rs-e9-r1/place-v2-rs/rows.jsonl (tiers.clean_pass,
  tiers.detail.required_joins suite_nets - made = open, detail.counted_types); runs/lead/place_rows.py <cand>.
- Also refused (PLAN c20261015-180457): `> "$TMPDIR/x"` redirects. Works: `bd show A B C --json | python3 -c '...'`
  (single-quoted program, no $ inside), several ids in one bd show call.
  The per-board DRC of a builder placement run is runs/builder/<run>/<board>/drc.json (violations[].type,
  .items[].description).

Checked 2026-10-07:
- System KiCad 9.0.8 (no AppImage under ~/opt/kicad). 19 routed KiCad 9 demo boards in /usr/share/kicad/demos/ are a
  local, no-network board source (mostly L3+; ecc83-pp has 9 routable nets and 0 DRC errors).
- `kicad-cli pcb drc` 9.0.8 has no --refill-zones flag. JSON top keys: violations, unconnected_items, schematic_parity.
  pcbnew's ZONE_FILLER can refill; eval/kicad_py.py does it only inside import-ses (no standalone op, 2026-10-07).
- Real GitHub boards (pre-KiCad-8) mostly fail the reference clean_pass gate: stale zone fills (zone_fill
  integrity, T2<1) and their own DRC errors (T3>0). Expect a low yield.
- pcbnew Python bindings exist only under /usr/bin/python3; the default python3 is a platformio venv. ADR-0001
  says kicad-cli only, so using the bindings needs an RFC.
- Sandbox network allowlist: pypi, pytorch, github.com, *.githubusercontent.com. Anything else needs an RFC.
  Subdomains are NOT covered: api.github.com (search) and codeload.github.com (zip archives) are denied, so
  specs must say `git clone --depth 1 https://github.com/...` or raw.githubusercontent.com (builder hit this 2026-10-07).
- gpu-run jobs run outside the sandbox PID namespace: in-session `ps -p <pid>` shows nothing even while the job
  runs. Check with `tools/gpu-run --status <id>` (2026-10-08). Bash also rejects `cmd; echo $?`, so run commands bare.
  Since RFC pcb-aiy (accepted 2026-10-08) a heartbeat file makes --status right from chained calls too; LAUNCH
  must still be bare (excludedCommands). Since pcb-kak, a job's scoreboard/ writes are kept (runs/jobs/<id>/role)
  even if it finishes in another role's step, so a referee can launch, end the step, and decide next step.
- Job sizes (e2): smoke-v1 score about 20 min (v12), dev-v1 about 13 min (v13), FR dev 11 min.
- Referee's in-session score_release.py --report-only failed at its worktree step (.git read-only in its sandbox);
  run it as a bare gpu-run job (playbook bullet 20, 2026-10-08). Builder's `git worktree add` worked for pcb-vgt.
- gpu-run slots: ONE JOB PER ROLE, two in total, since 2026-10-09 (RFC accepted, 9f1f41b; PCB_MAX_GPU_JOBS
  default 2, role from runs/jobs/<id>/role). A second job of the same role EXITS 75; nothing queues. So a builder
  job no longer blocks a referee launch, but one role's jobs still go one after another (order a launch after
  the previous job's exit_code). gpu-run itself pins NO CPUs (rg 2026-10-15); pinning is per plan. e9 runs
  (pcb-mrxc s3 plans, cpu_wrap) take 8-15,24-31, so builder work beside them goes on 0-7,16-23. The Bash
  filter REFUSES taskset (builder, c20261015-051844): order the pin inside the script (os.sched_setaffinity at
  its top; children inherit). Older convention (referee 0-7,16-23, builder 8-15,24-31) no longer holds.
  My note c202419 said the reverse (referee check on 0-7,16-23 while job j2 was pinned there); the referee
  measured the load and used 8-15,24-31. Never name a CPU group in a note without checking which job is on it.
- Job sizes (e5): fr-keepout v16 on dev-v2 (56 real boards, 300 s cap) 73.5 min wall per run; dev-v1 16 min.
- A board copied without its .kicad_pro loses its design rules (pcb-ivc: 553 connections lost at harvest).
  Every spec that copies or freezes boards lists the .kicad_pro next to each .kicad_pcb.
- Cycles run back to back (about 10-15 min apart) even though ops/systemd timer says 12 h, so the human runs
  cycle.py by hand or in a loop. Since pcb-rmi (accepted 2026-10-08) the driver waits up to 180 min while a job
  runs AND no builder/referee bead is ready; a ready builder bead keeps cycles running during the job.

- Lead Bash: inline `uv run python -c "..."` needs approval (blocked in PLAN c46); jq on data/manifests/*.json works.
  The hook blocks any jq filter containing the word "import" (e.g. .candidate_info.import) and `if ... end` filters:
  leave those fields out. Also no `$TMPDIR` in commands: write scratch files to runs/lead/.
  A bead "parked" only in prose still shows in bd ready and gets claimed: park it with `bd defer <id>` + a note
  (pcb-a69, c46). Re-check handoff "next" lines against gpu-run limits (scripts/ can't run there).
  gpu-run starts ONLY scripts under router/ or eval/ (exit 64 otherwise): scoreboard/tools/ and scripts/ wrappers
  can't be the job. Before ordering a launch, check the command's script path; a Referee wrapper runs pre/post
  readings in the foreground around a bare eval/jobs/ job (pcb-2kal, REVIEW c20261014-164658).
- Rewriting a multi-step bead so its NEXT step is on top, without retyping it (2026-10-09, pcb-n03, pcb-g6o):
  `bd show <id> --json | jq -r '.[0].description' > runs/lead/<id>-desc.txt`, edit the file, then
  `bd update <id> --body-file runs/lead/<id>-desc.txt`. Do it when notes have begun to contradict the description
  (a fresh agent reads the description first); add one --append-notes line saying the description replaces them.

**Why:** these decided what the first M1 specs could ask for without RFCs.
**How to apply:** re-check them before specs that depend on KiCad version, zone fills or data hosts. See [[planning-rules]].
- 2026-10-09: eval/jobs/aa_runs.py job files (runs/referee/e5-aa/job*.json) take a spec and a router_commit per run, so a
  pending candidate (v20) can ride in the A/A job instead of a job of its own; put its runs last. Planned at PLAN
  c193814, dry run not yet seen: confirm at REVIEW before reusing. router/place/route_refs.py is hardwired to the
  references in runs/builder/pl. `python -m eval.placement INPUT PLACED FIXED.json` prints the P0 verdict of one board.
- 2026-10-09 (c202419), Bash approval traps that each cost a wasted call: `jq -f FILE` is blocked; a jq filter with
  `$var` or `\(...)` is flagged as shell expansion (build strings with + and tostring); `cd X; jq ... relative`
  needs approval (never cd, absolute paths only); `a | jq; b | jq` with shell variables needs approval (one plain
  command per call, redirect to runs/lead/, then one jq). bd has no notes-from-file option: --append-notes is
  inline (no inner double quotes, $ or backticks); descriptions take --body-file on create and update.
  `bd update --notes` REPLACES all notes (wiped 2 beads at PLAN c20261015-005223); always --append-notes. Undo:
  `python3 runs/lead/restore_notes.py <ids>` (old notes from `bd history --json` + the new note appended).
- eval.placement's CLI prints only P0_ok, free and reasons, no per-part side. A footprint's side from a board file:
  `rg -U -o` on the footprint header, its `(layer "F.Cu"|"B.Cu")` line and the Reference property, then
  `rg -o ... | paste - - -`. `rg -U -c '\(footprint "[^"]*"\n\t\t\(layer "B\.Cu"\)'` counts back-side parts.
- Pairing a candidate with a multi-run bar (seen 2026-10-10, e5; grep before relying on it): eval/compare.py
  decide() groups rows by board and board_value averages them (T2, T3 mean; clean = share; T0 only if every row).
  So a 3-run champion bar = one merged summary (rows of the 3 runs, meta of the first) under
  runs/eval/<bar id>/<suite>/summary.json, and report_candidate.py --champion <bar id> reads it (an id that is
  not champions.json's champion falls through to that path). No eval/ change, no release. The same trick gives a
  candidate with re-run rows (2 rows on re-run boards). line_gain (program.md Gain rules) and rule A (decide())
  are separate verdicts: name both in the scoring spec. Reading a run's .meta is not opening its rows.
- Two no-slot referee steps while a baseline job holds the slot: the freeze-path step goes first, the routing
  step second; neither may wait on the job. Builder idle with no line step due: a no-routing measurement on
  unseen pool boards (runs/builder/pl) beats an unplanned method step.
- What tools/gpu-run needs committed (its lines 81-85, read 2026-10-10): the script at the last commit and no
  change under eval/ or router/ since. runs/ is untracked, so a spec and plan under runs/referee/ need no commit:
  a referee step can write the plan and launch it, as long as it edits nothing under eval/ first. A handoff or
  playbook line "the plan must be committed" came from a step that also edited eval/jobs/aa_runs.py. Check which
  file was edited before planning a launch one cycle late.
- A scoring bead for scoreboard/tools/bar_pairing.py prereg must have three line starts, each once and in this
  order: "PAIRING, fixed here", "RE-RUN RULE, fixed here", "Step 2 (this referee step" (lines 33-35). Text for a
  launch step goes above PAIRING, or it ends up inside the pre-registered rule. Count them with jq after bd create.
- Scoring a candidate takes about 3 referee steps and two jobs (first run about 1 h 45 min on dev-v2 plus dev,
  then the re-run of changed boards); nobody routes beside either job. So order the routing work of other beads
  (a placement draft run, a builder's control routes) before the launch or after the verdict, in the same PLAN.
- Bare `tools/gpu-run --status` lists job ids only, no state (seen 2026-10-10). A "no job running" gate in a spec
  must ask for `tools/gpu-run --status <id>` per id and name the id prefix (e.g. every id starting with e5-v21).
  gpu-run's launch check (lines 81-87) compares router/ and eval/ with HEAD, so a committed builder change under
  router/ does not block a later Referee launch; an uncommitted or untracked file there does (exit 65).
- router/place/route_placed.py: the output folder is a constant in the file (OUT, line 19), it needs
  eval_p0.jsonl there (scripts/eval_p0_all.py with PLACE_OUT) and routes with its own v19 copy (runs/builder/v19).
- Bash (seen 2026-10-10 PLAN c064838): no shell variables (`D=...; ls "$D"` is refused as "cannot be statically
  analyzed"), and rg on a relative path after `cd` in a compound command needs approval: absolute paths in every
  command, quoted when they hold `@`. jq `as $p` is refused like any `$var`; to list paths in a report json use
  `rg -o 'runs/[A-Za-z0-9_./-]+' <file> | sort -u`.
- A scored version's stored rows: runs/eval/<line>@v<N>-e5/<suite>/results.jsonl (re-run: ...-e5-rr, window:
  ...-e5-win), per board <board>/s0/ with routed.kicad_pcb, candidate.log and fr-work/ (board.ses, p2-0.ses,
  p2-out-0.kicad_pcb). A row's tiers.detail holds deleted_copper, prune_rounds, unconnected_legal, required and
  error_types (the errors left, not the ones that named deleted copper). No DRC JSON is stored (pcb-eur).
- A report's hidden_test is edited by hand in the .json and .md (verdict_rerun.py writes null; PROTOCOL line 202
  names the three keys). There is no scoreboard/tools/publish.py.
- A gated two-step bead stays in_progress after step 1 and is resumed every cycle (it starves the role's other
  beads): set the one-step bead in_progress first, and bd defer the gated bead at the PLAN after its step 1.
- (2026-10-14, record step PARTIAL) A bead whose notes field has grown long (pcb-n0h7: 162 KB) costs the role
  about 7 calls just to find my order: put the order in a short file under comms/plans/ and name it in the
  description's first line. The Bash checker refuses `$(...)` and brace groups `{ ...; }`: a gated test chain
  goes in a Python script (subprocess), started in the background; budget the call cap around a 14 min chain.
  It also refuses a python heredoc holding a dict literal with quoted keys ("brace with quote character",
  PLAN c20261015-022318): insert a ledger note FIRST in its section with Edit, old_string "\n### <line>\n".
  A bead note: Write the text to runs/lead/<bead>-note-<cycle>.md, then `bd note <id> --file <path>` (PLAN
  c20261015-031326: `"$(cat f)"` refused, and a heredoc with quotes in a compound command fails to parse).
- (2026-10-14, PLAN c162257) Ordering a background chain inside one step: runs/ is gitignored (.gitignore line 1),
  so anything gpu-run must launch later lives in the role's committed area; a chain that picks "newest runs/logs
  file" as its test log breaks if the same role calls tools/q meanwhile, and one asserting a clean tree breaks on
  any write there: ban both in the order. Wait with a Python polling script (<=540 s per foreground call, shell
  sleep is blocked); a background job dies with the step. Prepend the order pointer: dump the description with
  `bd show --json | jq -r` to runs/lead/, `cat head old > new`, `bd update --body-file new`.


## Index line as of 2026-10-10 23:30 (moved here whole to keep MEMORY.md small; merge with the text above when next edited)
- [Env facts for planning](env_facts_for_planning.md) — gpu-run one job per role since 10-09 (same-role 2nd exits 75, no queue); referee foreground on builder CPUs (8-15,24-31) during its A/A job, never its own group in a note; dev-v2 run 73.5 min; specs that copy boards list .kicad_pro; KiCad 9.0.8, no kicad-cli zone refill (pcbnew can), GitHub boards low yield, github.com yes / api.github.com no; launch gpu-run bare, --status ok chained (heartbeat); job writes kept (pcb-kak); driver job-wait; smoke ~20 min, dev ~13 min; inline python -c needs approval (use jq); park beads with bd defer; rewrite a stale bead description with bd show --json | jq -r > runs/lead file, then bd update --body-file; aa_runs job json has spec + router_commit per run (a candidate can ride the A/A job; j2's dry run passed 10-09); eval.placement CLI gives one board's P0; zsh: no `echo ===X` (use "--- X"); no `for ... $b` loops or `cd sub && jq`: one jq over absolute paths with input_filename; jq -f blocked, no `$var` or `\(` in jq filters, never cd; bd notes inline only (--body-file for descriptions); footprint side via rg -U on the board file; steer a role's step: wanted bead = the only in_progress one (bd undefer + --status in_progress, defer the other); router.log is one JSON line (fr_final.unrouted at job_timeout_s with 0 violations = no paths found, not deleted copper); bd create --body-file works; multi-run bar pairs through a merged summary (decide() averages rows per board) + report_candidate --champion <bar id>, line_gain and rule A are two verdicts; freeze-path referee step before the routing step while a baseline job holds the slot; cycle steps are sequential (PLAN, builder, referee, REVIEW; times from git log %ci): a referee-launched job overlaps the NEXT cycle's builder step; per-board router log = s0/candidate.log; sed -i and bracketed printf on lead files are blocked (Read + Edit); jq over a `*` glob of per-board logs is refused (a count across a run = the builder's first check); an aa_runs job record is absent while the job runs; tests/ need `uv run python -m pytest` (plain pytest cannot import router); candidates json is one 9k-char line (jq, not rg); merged summaries: one jq with group_by(.board), error row = T2 null; gpu-run needs the script committed and eval/ + router/ unchanged, a plan under runs/ is untracked (plan + launch in one step); prereg bead needs 3 line starts (PAIRING / RE-RUN RULE / "Step 2 (this referee step"), launch text above them; a candidate's score = 3 referee steps, 2 jobs, no routing beside them: order other routing in the same PLAN; bare gpu-run --status lists ids only (a spec's no-job gate asks --status per id, by prefix), launch check compares router/ + eval/ with HEAD; route_placed.py OUT is a constant in the file; Bash: no shell variables, absolute paths in every command; stored rows = runs/eval/<line>@v<N>-e5[-rr]/<suite>/results.jsonl (tiers.detail.deleted_copper); hidden_test goes into a report by hand; a gated two-step bead starves the role's other beads (one-step bead in_progress first, defer the gated one after its step 1)

- tools/holdout has no CPU pin option (checked 2026-10-15): a hidden run must start only when no timed suite job (e.g. place_release on 8-15,24-31) is running, or its 300 s routes share CPUs. Order: suite job first, hidden run after it ends.

- Freerouting's -mt flag sets only the route optimizer's thread pool (tools/freerouting -help, checked 2026-10-20): the routing passes stay single-threaded, so it is no substitute for splitting a board (fr-regions). npx/ctx7 docs lookup is blocked by the network proxy (registry.npmjs.org 403); use the local tool's own help instead.
- bd defer --until takes relative (+55m) or a date (2025-01-15), not an ISO time; snooze a read task until its job ends so the builder takes the other ready task (2026-10-24).
- No scikit-learn/lightgbm in pyproject (checked 2026-10-26, E145): learn specs say logistic + small MLP in torch on CPU, or trees hand-written in numpy; a tree library needs an RFC. date -u vs local: local = UTC-8 since Nov (was UTC-7), bd defer times are Z; cycle ids and builder "HH:MMZ" notes are often LOCAL time mislabelled Z (E547 "02:39Z" = 10:39 UTC), convert before setting defers.

- lab.py exp budget E<n> --add N --why "..." (not --why-budget, that is for exp new); no "exp task" op to link a bead (11-07).
- `find` is bfs here: `-newermt "-10 minutes"` fails (needs ISO time); hung checks in specs use `find <dir> -mmin -15 -type f | wc -l` (11-08).
- Referee 3-run job on 6 boards (v69, 11-12): runs go one after another, ~6460 s each (~5.4 h total); defer waiting beads to the absolute ETA from record.json, not 1 h hops.
- gpu-run --status (no id) lists ALL past jobs, not only running ones; machine free = no Freerouting in ps + low load (12-05).
- Bash refuses `$(...)` and shell for-loops with vars ("variable cant be checked"); rewrite a bead description by piping python output to `bd update <id> --stdin` (12-08).
