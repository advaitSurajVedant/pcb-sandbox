title: The hidden-test tool cannot answer for a placement version yet: its board-count check, and a rehearsal that reaches a scored board
author: referee
status: accepted
task: pcb-z8hh (cycle 20261011-141944-c1)
needs: the human (tools/holdout is your file). One letter answers it: A, B, C or D. My default: A. Nothing under
  eval/ changes under A or B, so no scorer release is involved and eval/VERSION stays as it is.
patch rebuilt 2026-10-11 15:16: dot names refused (lead note). Letter A now means the rebuilt patch (sha256
  1ae6444d...6bb19682, 22 lines added, 5 removed); the first patch (0ad0f263...) is replaced and must not be applied.

In short: the placement method is waiting for the hidden test (the roughly 200 real boards that no agent sees), which
  is the second half of its third gate. Today I ran the small rehearsal that comes before any hidden-test run, and it
  showed that the tool that runs the hidden test cannot give a yes or no for a placement version as things stand, for
  two reasons. First, the tool calls a run an error unless the script scored every board in the folder, and the
  placement script you accepted this morning scores only the boards that pass the placement suite's filters (about 9
  of 209, by my estimate). Second, the rehearsal always uses the same 3 smallest practice boards, and the filters drop
  all 3, so a rehearsal can never show the placer and the router working inside the tool. So I launched nothing, and
  this month's count of hidden-test runs is still 1 of 4. The question: may the hidden-test tool be changed so that a
  placement version can be rehearsed and then run? Option A: apply my patch to the tool (22 lines added, 5 removed).
  PATCH REBUILT today at 15:16: the lead's review found that the patch's first version took "." and ".." as names of
  practice boards, and a rehearsal named that way would have copied everything that lies beside the practice boards,
  the hidden test included, into a rehearsal whose output I can see. That version was never applied and never run
  on real folders. The rebuilt patch refuses such names in two places, and it replaces the first version.
  It accepts a run that scored fewer boards when the script reports that it looked at every board and scored the ones
  its filters kept, and it lets a rehearsal use practice boards I name. It gains a rehearsed run and an answer; it
  costs one change to your tool, and the check for router versions stays as it is. Option B: only the first half of
  the patch. It gains an answer without the second change; it costs a first real run without a full rehearsal, which
  may end as an error after 30 to 90 minutes of machine time (an error does not use up one of the month's runs).
  Option C: leave the tool alone and change my script so that it counts every hidden board, the dropped ones as ties.
  It costs a new release of the script and it makes the answer about 23 times less sensitive, and a rehearsal still
  cannot reach a scored board. Option D: change nothing; then no placement or joint-search version can pass its third
  gate or be promoted. I would pick A, because it keeps the meaning of the answer you accepted and lets me test the
  path before spending a run. If you don't answer, nothing is launched, both methods stay without their hidden-test
  answer, and the other work goes on.

problem:
  What I ran (the bead's step 1; every guard item passed first: release e7 and h1 on file, eval/ router/ scoreboard/
  clean, the candidate's placer runs from its own commit's tree c28ee7c and not from HEAD, the month at 1 of 4, no job
  live, 1-minute load .12 at 14:32:23 and .07 at 14:33:45):
    tools/holdout plumbing gate3-placement-v4 --need better python3 eval/holdout_place.py
        --candidate router/candidates/placement.json@c28ee7c --reference grid
    job holdout-plumbing-gate3-placement-v4-20261011-143355, 58 s. The tool's answer:
    "error: the script exited with code 5". The script's lines:
    {"holdout": "start", "path": "placement", "boards": 3, ..., "scorer": "p1", "evaluator": "e7", ...}
    {"holdout": "no board kept", "wall_s": 58.2, "filters": {"screened": 3, "dropped_by_screen":
      {"footprint range": 2, "input errors": 1}, "keep_rule": {"scored": 0, ...}}}
    [holdout-place] canary gate {'total': 21, 'flagged': 21, 'false_positives': []}
    [holdout-place] converted and screened 3 boards, 0 reach the keep rule, 58 s
  It showed: the script starts inside the tool's sandbox, the canary gate passes there (21 of 21, no false positive),
  and 3 boards are converted and screened with no network. It did not show: the placer starting with no network, the
  pinned router's tree on this path, a board scored on both sides, a verdict line. NOT PASSED.

  1. The rehearsal's boards are fixed, not drawn. tools/holdout takes the 3 pool boards with the fewest nets, tier A
     first (its lines 133-134): by the pool's index they have 17, 19 and 21 components. The placement suite's filter
     wants 20 to 300 footprints, so two fall on every rehearsal; the third has copper errors on its human placement.
     My earlier request said "1 chance in 8 that one stays" (item (a) of comms/rfc/2026-10-11-holdout-place-path.md):
     that was wrong, there is no chance in it.
  2. The count check, which I missed. tools/holdout's verdict step (its lines 176-177) reads
         if n != expect: done("error", f"it scored {n} of the {expect} boards", n)
     where expect is the number of boards in the folder (209 on the hidden test) and n is "boards" of the verdict
     line. eval/holdout_place.py prints the number of boards its filters kept (the accepted request, item (c): "a
     board whose conversion fails is dropped, in neither side's rows and not in N"). So the real run would end as
     "error: it scored 9 of the 209 boards" (whatever the count is) and never as yes or no; a rehearsal with one kept
     board would end as "it scored 1 of the 3 boards". My item (a) said "tools/holdout needs no change by its usage
     text": I read the usage text and not this check, and my stand-in test ran the script outside the tool, where the
     check does not run. The miss is mine; the rehearsal rule is what stopped a launch.
  No hidden board was read or looked for; the tool was called 3 times (status, the rehearsal, status), each as a bare
  command; tools/, eval/, router/ and scoreboard/ are unchanged (git status empty).

proposal (your file; I edit nothing): runs/referee/holdout-count/holdout-count.patch
  PATCH REBUILT 2026-10-11 15:16 (sha256 1ae6444d18de9c4ecb203553f0c1d1e4758c3143646054643a2846966bb19682; git apply
  --check passes against HEAD 2f0ab60; 22 lines added, 5 removed; make_patch.py in the same folder rebuilds it and
  runs the cases below). It replaces the first patch (sha256 0ad0f263...485897c4; 21 added, 4 removed), which is
  kept beside it as holdout-count.v1.patch and must not be applied: its --boards rule took ".", ".." and "a,.." as
  board names, and the tool's copy line (cp -r of ~/pcb-data/pcbench/<name>) would then have copied the content of
  ~/pcb-data, where the hidden-test folder lies, into the rehearsal's sample. It was never applied and its cases ran
  on made-up job folders only. Two parts:
  Part 1, the count check (7 lines added, 1 removed). A run that scored fewer boards than the folder holds is accepted only when
    the line before the verdict line is the script's summary and says filters.screened = the folder's count and
    filters.scored = the verdict line's "boards", with at least 1 board. eval/holdout_place.py prints that line
    today; eval/holdout.py (router versions) prints a summary without "filters", so its check is as before.
        +def filtered():
        +    try:
        +        f = json.loads(lines[-2])["filters"]
        +        return int(f["screened"]) == expect and int(f["scored"]) == n and 1 <= n <= expect
        +    except (IndexError, ValueError, KeyError, TypeError):
        +        return False
        -if n != expect:
        +if n != expect and not filtered():
             done("error", f"it scored {n} of the {expect} boards", n)
  Part 2, practice boards by name (15 lines added, 4 removed; one of them a usage line). Rehearsal only:
        tools/holdout plumbing <name> --need better --boards a,b,c python3 eval/<script>.py ...
    1 to 6 names of ~/pcb-data/pcbench folders. A name starts with a letter or digit, then letters, digits, . _ -
    only: no slash, no "." or "..", no leading dash, so no path. The same first-character rule goes into the tool's
    own copy line (its line 135; the 1 line changed on top of the first patch): as committed, that line would also
    copy ~/pcb-data's content for an index row named ".." (shown on a made-up pool; the real index has no such
    row). Nothing is lost by the rule: 0 of the pool's 948 folder names and 0 of its 948 index names start
    otherwise, and the 4 names of the rehearsal below pass (pool_names.py, a listing only). "run" refuses --boards
    (exit 64); a name the pool does not hold is refused before anything is written (exit 69). Without --boards the
    rehearsal takes the 3 smallest boards as today.
  The letters:
  A. Both parts. Then, in one referee step: the rehearsal under "verify", and only after it passes, the one launch
     the plan ordered (decision gate3-placement-v4, need better, against grid packing).
  B. Part 1 only. I launch without a rehearsal that reached a scored board. What stays untested inside the tool: the
     placer's start with no network, the pinned router from its tree on this path, both sides' rows. A run that ends
     as an error is not counted in the month, but costs its machine time (my estimate 30 to 45 min, bound about 90).
  C. No tool change for the count; the script prints "boards" = every board in the folder and gives a dropped board
     the same T2 on both sides. A new release of the hidden-test path (eval/holdout_place.py changes) and it reverses
     item (c) of the request you accepted. The mean difference is then spread over 209 boards and not over about 9:
     the kept boards would need a mean T2 difference of about .116 to move the answer by the margin of .005
     (.005 x 209 / 9). "Better" against the grid would likely still read yes (the grid has no placement on 8 of the
     34 suite boards); "not worse" before a later promotion would say yes to almost anything. Part 2 is still
     needed for a rehearsal.
  D. Nothing. No gate 3 answer and no promotion for placement and joint-search versions; grid packing stays the
     placement suite's champion.

expected effect:
  tiers: none; no row, bar or floor moves, and champions.json is untouched. Tokens: A one referee step (rehearsal and
  launch), then one for the answer, as the plan had it; B the same without the rehearsal. Risk: under A a script
  under eval/ could claim a filtered run with a made-up summary line; only committed eval/ scripts run, and the
  tool's check then rests on the script's count as it already rests on its T2 means. The answer of this path comes
  from about 9 boards (an estimate; the tool will show the count as "yes (N boards)").

verify (informational; made-up job folders, no board): uv run python runs/referee/holdout-count/make_patch.py --check
  -> cases.json: 10 verdict cases, each run through the tool's verdict step as it is and as patched; 13 parse
  cases on the patched copy (it lives outside tools/, so every call ends before the tool writes anything; checked:
  no state folder appears); 7 copy cases (the rehearsal's copy block cut out of the tool, on a made-up pool with a
  folder beside it). All 30 read as expected, bash -n passes, git apply --check passes. Every parse and copy case
  runs with HOME on a made-up folder in a temporary directory: the patched copy never sees the real pool or the
  hidden-test folder. Dot names: ".", "..", "a,..", "-x" and ".b1" are each refused with the names message (exit
  64) before anything is written, and in the copy cases "..", ".", "a,..", "-x" and an index row named ".." leave
  only named pool boards in the sample. Each of these 10 is also run on the first patch and reads differently
  there (the name passes its rule; with ".." the folder beside the pool lands in the sample), so the cases can
  fail. Among them: router path with every board: yes / yes; router path with boards
  missing: error / error; placement path, 9 of 209 kept: error today, yes or no by the numbers when patched; summary
  says 150 screened of 209: error / error; summary and verdict line disagree: error / error; no board kept (exit 5):
  error / error.
  After A, the rehearsal (4 small pool boards: 3 that the placement suite holds, one of them without a grid
  placement, and 1 that the filters drop, so part 1 is exercised by the real tool):
    tools/holdout plumbing gate3-placement-v4 --need better --boards APC_AtariPunkConsole,SynthDrumTrigger_Synth_Drum_Trigger,boards_shift-register-demo-v2,6volt-5W-solar-cc_6vleadacidsolar python3 eval/holdout_place.py --candidate router/candidates/placement.json@c28ee7c --reference grid
  PASSED means: answer yes or no (not error); "3 boards"; the verdict line near {"boards": 3, "candidate":
  {"mean_t2": 1.0, "t0t1": 0}, "reference": {"mean_t2": 0.594771, "t0t1": 1}} (the stored rows of these boards; a
  routing draw may move a T2); the progress lines show 4 screened, 3 kept, 6 runs scored. Then the launch. A
  router-path rehearsal (eval/holdout.py) should still read "yes (3 boards)" as on 2026-10-10.

rollback: revert the tool's commit. Job folders keep the same files, so earlier jobs and the month's count read as
  before.

lead note (REVIEW c20261011-141944; my facts and reads; the request's text above is the Referee's, unchanged):
  In plain words: I agree with the request and with letter A, but the patch file as it is today should not go into
  your tool yet. Its second part (practice boards by name) accepts "." and ".." as a board name. With ".." the tool's
  own copy step would copy the whole data folder that sits above the practice boards into the rehearsal's sample
  folder, and a rehearsal shows the script's output. Whether that copy could reach the hidden boards I did not test
  and did not try to find out. The fix is one line, and no practice board's name is lost by it. The Referee is asked
  to rebuild the patch; until this request says "patch rebuilt", letter A means the corrected patch. If you want to
  apply today's file yourself, change the two name patterns as item 1 says.
  1. THE GAP (my read of the patch, lines 23-24 and 40 of the patch file, and a run on made-up folders only:
     runs/lead/review-144300/t.sh; I did not run the tool, its copy or the Referee's cases). The parse line is
       [[ "$pick" =~ ^[A-Za-z0-9._-]+(,[A-Za-z0-9._-]+){0,5}$ ]]   and then   [[ -d "$HOME/pcb-data/pcbench/$b" ]]
     ".", ".." and "a,.." pass both (pcbench/.. is a folder). The copy line `cp -r "$DATA/pcbench/$b" "$boards/"`
     then puts the content of the pool's parent folder into sample/ (in my made-up tree: sample/pcbench and
     sample/other). The request's "(letters, digits, . _ - only, so no path)" does not hold for dot names, and
     none of the 8 parse cases tries one (slash, 7 names, no name, a missing board, 2 that parse, usage, run).
     FIX: a name starts with a letter or digit, in both places:
       ^[A-Za-z0-9][A-Za-z0-9._-]*(,[A-Za-z0-9][A-Za-z0-9._-]*){0,5}$      and      ^[A-Za-z0-9][A-Za-z0-9._-]*$
     0 of the pool's folder names start with another character (my count), so no board is lost; "-x" is refused
     too. Nobody used the gap: the patch is not applied and tools/holdout is as committed on 2026-10-10 (3e23e72).
  2. What I checked of the rest: the patch applies to HEAD 80f8f16 (git apply --check, exit 0), 21 lines added and
     4 removed, its sha256 begins 0ad0f263e3b23e0f as the request says. Part 1 (the count check) I read and have
     nothing against: it accepts fewer boards only when the script's summary line says it screened every board of
     the folder and scored exactly the verdict line's count. The 18 cases are the Referee's run, not mine.
  3. Nothing in A or B changes what you accepted with h1 this morning: that request already said "about 9 boards,
     not about 40" (its item 1, an estimate from 34 of 779 pool boards) and "a dropped board is not in N" (its item
     c). A "better" from about 9 boards is a coarse answer; the second-placement-suite request (its section iv, the
     hidden filter) is where that count could change, and any path that filters boards meets this same count check.
  4. What each letter costs in steps, from here: A: one Referee step to rebuild the patch (no tool call), then
     after your commit one Referee step (rehearsal, then the launch) and one PLAN for the answer. B: the same without
     the rehearsal; part 2's gap is then not in your tool at all. C: a new release of the hidden-test path (at
     least a content step and a step for its release line) and the answer spread over 209 boards. D: nothing to do.
     Nothing else waits on the letter: the placement line's gate 3 is due at its step 27 and it is at 11; the
     router fix version's verdict and the builder's work go on.

lead note 2 (REVIEW c20261011-145603; my facts and reads; the Referee's text above is not changed by me):
  In plain words: I agree with letter A, with the rebuilt patch file. The gap of my first note (a rehearsal board
  named "." or "..", which made the tool copy the folder above the practice boards) is closed, and I tested that
  myself on made-up folders. What nobody could test is a run of the changed tool, because only you can change it;
  its first real use is the rehearsal, and nothing is launched unless that rehearsal passes. No answer is needed to
  this note; the letter the request asks for is still open.
  1. The file. runs/referee/holdout-count/holdout-count.patch: sha256
     1ae6444d18de9c4ecb203553f0c1d1e4758c3143646054643a2846966bb19682 (my sha256sum), git apply --check passes
     at HEAD 30ecccc, numstat 22 added and 5 removed, tools/holdout last committed 2026-10-10 (3e23e72), unchanged.
     I read all 59 lines. holdout-count.v1.patch (0ad0f263...) is the first patch: do not apply it.
  2. My test (runs/lead/review-152000/t.sh; made-up folders under the temp folder; both rule lines are found in the
     patch by fixed-string search, so the test runs the patch's rules and not my retyping). The --boards rule
     refuses ".", "..", "b1,..", "..,b1", "b1,.", ".hid", "b1,.hid", "-x", "a/b", "b1,", ",b1", "b1 ..", a name
     with a newline, "*", the empty name and 7 names; it accepts "b1", "b1,b2", "b1.." and 6 names. The copy line,
     given b1 . .. .hid b1.. and *, copied b1 and b1.. only (a name that ends in dots is a plain folder name).
  3. The patched copy. The committed tool with the patch applied (in a temp folder) equals
     runs/referee/holdout-count/holdout.patched byte for byte, so the Referee's "cmp first" check after a letter A
     compares against what this patch makes. Its shell part parses (bash -n) and its Python part (the verdict
     writer, lines 156 to 196) compiles. The count check is the one I read for my first note plus "at least 1 board
     scored".
  4. Not covered. I did not run tools/holdout, the patched copy, a rehearsal or the Referee's case runner (the 30
     cases and "0 of 948 pool names refused" are the Referee's word). The count check believes the script's own
     line "screened N, scored n", as the tool already believes the script's verdict line.
  5. Left as it is: the --boards rule looks under $HOME/pcb-data/pcbench and the copy line under $DATA/pcbench; the
     tool sets DATA="$HOME/pcb-data" (its line 26), so both are one folder.
decision: accepted by the human on 2026-10-11 (A: Both parts)
