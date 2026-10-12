GOAL. One table and one word. placement-v4 + the pinned router leave 22 boards of the second placement set's
candidates open (runs/builder/pool-open-stage/boards.tsv: 22 rows; columns open_a, open_b, stage_a, stage_b).
joint-search-v2 (router/candidates/joint-search.json: python -m router.search.place_search; state 0 = placement-v4's
placer, then the same placer at other settings, each placement valued by the pinned router, the best returned) gained
on place-v1 (22 clean against 19). Nobody has run it on these 22 boards. Question: on how many does a setting other
than state 0 route better by the search's own value, and does the returned placement close any?
[measure]: no line, counts on none. Informational: one run per board; these boards are no suite (no bar, no floor).
No version, nothing registered, no edit under router/ or eval/.

HYPOTHESIS (fixed before the data): the search closes 3 or more of the CORE boards.

INPUTS (stored; read, never change).
- The set: boards.tsv above. CORE = rows with open_a > 0 and open_b > 0 (expected 20). FLIP = the other rows
  (expected 2; run last, reported, not in the word).
- Per board, the search's input: the starter board and the fixed list that placement-v4's stored placement was made
  from (runs/builder/pool-v2/<board>/ and runs/builder/pool-v2-b6/<board>/; their README.md and boards.txt name the
  files; scripts/pool_time.py and scripts/pool_ref_route.py already resolve these boards).
- The candidate's command exactly as router/candidates/joint-search.json has it, {budget_s} = 300.
- The Referee's stored run of joint-search-v2 on place-v1 (scoreboard/reports/2026-10-11-joint-search-v2-place-v1-e7.md
  names its run folder): its meta gives the jobs count J.

ITEM 0 (no routing except d; at most 8 calls; write runs/builder/pool-search/item0.json).
a. Same code? git diff --stat e1d8e17 HEAD -- router/search router/place router/fr_keepout router/candidates
   (e1d8e17 = the commit of the registered joint-search-v2 spec). Name the files that differ and say whether the
   registered command reaches the change with its default flags. If place mode's default behaviour changed: STOP
   (a note with the diff's file list, no routing).
b. The set: CORE and FLIP names and counts. A board without a resolvable input is listed NO INPUT; go on with the rest.
c. J from the Referee's meta. Boards per wave = min(J, 4), with taskset as scripts/pool_time.py used it.
d. One-board check, DasBlinkinput alone: the search's record must show state 0 and every trial with a value. If
   trials end with a router error instead of a value: STOP (note with the error line; do not work around it).
e. uptime at every wave start; a row whose wave started with load1 above 8 is marked LOADED and leaves the word's n.

WAVES. Foreground only: no background process, no tools/gpu-run. One Bash call per wave (timeout 600000). The search
ends by itself within 300 s; the script kills a board at 420 s (row NO-RECORD). CORE first, by name; FLIP last.
From minute 55 of the step start no new wave: boards not run read NOT RUN and the table is written with what is there.

PER BOARD, from the search's own record (name its file and keys in the README): state 0's value (shorts, unconnected,
errors); per trial the setting's name and its value, or why it has none; which state was returned; wall_s; sha256 of
the returned placement. Table columns: board, set, open_a, open_b, s0_unconnected, best_trial, best_unconnected,
returned, class, wall_s, load1, confirm_open.
Class, by the search's own values:
- S0-CLOSED: state 0 itself has shorts 0 and unconnected 0 (closed without a move; counts for nothing).
- CLOSED: the returned state is a trial with shorts 0 and unconnected 0, and state 0 has unconnected above 0.
- BETTER: not CLOSED; the returned state is a trial whose unconnected is below state 0's by at least 2 and by more
  than the absolute difference of open_a and open_b.
- CUT: state 0 has no value, or fewer than 2 trials have one (time ran out). Leaves the word's n.
- SAME: every other full record.

CONFIRM (CLOSED boards only, at most 6, after the waves). Route the returned placement once with the pin through
eval.e2e at budget 300, the way scripts/pool_time.py does it at 540 (routing and scoring in separate calls when one
call would pass 600 s). confirm_open = the scorer's open count. CONFIRMED = confirm_open 0.

WORD (CORE rows with a full record that are not LOADED; n of them; fixed here).
- SEARCH-CLOSES: CONFIRMED on 3 or more.
- SEARCH-PARTLY: CONFIRMED on 2 or fewer, and CLOSED + BETTER on 5 or more.
- SEARCH-NO: neither.
- NOT MEASURED: n below 14.
Write beside the word: between placement-v4's own two stored routes 2 of the 22 boards went from open to closed, so
1 or 2 closes can be noise; 3 is a lean, not a proof. The trial table (which setting wins on which board) is the
second deliverable whatever the word.

NOT IN THIS STEP. No new setting and no tuning. No board outside the 22. No second run of a board because of its
row (only for a NO-RECORD caused by your own script's fault; the README says which). No hidden-test call. A script
under scripts/ may import router.search and eval.e2e; it edits nothing there.

DONE WHEN. runs/builder/pool-search/: table.tsv, summary.json (word, n, count per class, confirm rows, item 0),
README.md (at most 40 lines). scripts/pool_search.py and a test in tests/ for the class and word rules on made-up
rows (every class and every word reached). A run card in registry/runs/. The task closed with the word and the
counts in the close reason. Handoff.

BUDGET. One step: 60 turns, 90 minutes. Call plan: item 0 = 8; script and test = 10; waves = 6 to 8 (4 boards a wave,
about 5.5 minutes each); confirm = 2; table, card, close, handoff = 8. If no wave has run by call 40: stop coding,
write what item 0 found as a note on the task and leave it open. If the step ends with fewer than 14 CORE rows:
word NOT MEASURED, note with the rows done, task left open for a second step (it runs only the NOT RUN boards).
