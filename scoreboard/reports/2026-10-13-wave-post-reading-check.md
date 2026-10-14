# What the reading after each wave checked in the published place-v2 runs (pcb-kjca, 2026-10-13)

INFORMATIONAL. No row scored, no verdict, nothing routed, no published file changed, no file under eval/ touched.

In short: every published place-v2 run was made in waves, with one reading before a wave and one after it. The
reading AFTER a wave held less than the reading before it: it never checked that the code archives a run executes
still equal their commits, nor the rule that says which eval/ tree counts. No published report claims that it did.
No verdict rests on the missing reading. For the new release the reading after a wave should repeat the full check
(paragraph added to the release plan).

## 1. What each reading holds (read from the stored records, 12 runs, 157 full readings)

| reading | archive trees equal their commits, blob for blob | same tree as the release, or the tree rule | git status of eval/ | rows' status fields |
|---|---|---|---|---|
| check (once before a run) and pre (before each wave) | yes | yes | yes | no |
| post (after each wave, and `summary`) | NO | NO | yes | yes |
| full (the search's recorder only, added in run 1 after wave 6) | yes | yes | yes (one text for eval/ and router/) | no |

The same in all four recorders (grid, placement-v4, joint-search-v2, joint-search-v3): the three later ones load the
grid's post. The post reading also writes the HEAD commit, kept in the run folder for the last wave read only.

## 2. The witness after the last wave, per published run (9 runs of 35 rows)

A wave's post is followed by the next wave's pre, which holds the full check: 8 of 9 waves in each grid run, 11 of 12
in each placement-v4 and search run. After the last wave:

| run | last wave's post | a full reading of its own run after it | first later full reading of the same pinned-router tree | of the same placer or search tree | eval/ at the last post (status empty + the commit written, compared with the release through git today) |
|---|---|---|---|---|---|
| grid aa1 | 10-12 01:09:28 | none recorded | 1 min later (next run) | no placer tree | edbf028: the release tree |
| grid aa2b | 10-12 02:22:40 | none recorded | 46 min later (next run) | no placer tree | 1e1089b: the release tree |
| grid aa3b | 10-12 04:43:50 | none recorded | 71 min later (placement-v4 run 1) | no placer tree | 82a30c9: the release tree |
| placement-v4 r1 | 10-12 06:37:45 | none recorded | 33 min later (run 2) | 33 min later (run 2) | a4ed702: the release tree |
| placement-v4 r2 | 10-12 07:52:22 | none recorded | 140 min later (run 3) | 140 min later (run 3) | 1d95582: the release tree |
| placement-v4 r3 | 10-12 10:55:25 | none recorded | 286 min later (the search's run 1) | NONE in any record file | 0cfccf2: passes the tree rule |
| joint-search-v2 r1 | 10-12 17:30:25 | yes: after-12 at 17:30:25 and after-summary at 17:30:40, both passing | (its own) | (its own) | 88cd7b9: passes the tree rule |
| joint-search-v2 r2 | 10-13 02:38:07 | yes: after-12 at 02:38:07, passing | (its own) | (its own) | 04a6bcd: passes the tree rule |
| joint-search-v2 r3 | 10-13 04:44:54 | yes: after-12 at 04:44:54, passing | (its own) | (its own) | 71f01c1: passes the tree rule |

- The search's runs: run 1 has 8 full readings (after waves 6 to 12 and after the summary), runs 2 and 3 have 12
  each; all 32 pass. Run 1's waves 1 to 5 have the next wave's pre only. Each after-12 reading carries the same
  second as the rows file's last write and as the post reading; the order inside that second is not recorded.
- A later reading shows a tree as it stood THEN. Between a last post and that reading nothing read the archives.
- The three runs that are not published (grid aa2 with 4 rows, aa3 with 8, joint-search-v3 r1 with 18) are in the
  table file only. joint-search-v3's eval/ reads "neither" in my script, which knows the release tree and h2's rule
  but not the g1 amendment its pre readings ran under; it is outside this task.

## 3. The sentences (98 hits in 56 files and 3 tasks' notes; most are load readings, not tree checks)

Says no more than the recorder did:
1. scoreboard/tools/place_v2_search_run.py:72, printed at line 15 of the search's three run reports: "127 files,
   checked blob for blob at every wave". Done in every wave's pre and in the full readings; names no reading.
2. place_v2_search_run.py:57, printed at line 16 there: "every wave's checks pass in both steps".
3. place_v2_search_run.py:200, key split_every_wave_clean_eval_and_tree_rule = status empty at pre and at post,
   tree rule at pre. The name does not say which reading holds which part; this line does.
4. place_v2_version_run.py:32, printed in placement-v4's run 3 report (line 12): "the placer's archive tree equals
   c28ee7c blob for blob (the recorder's check)". The recorder's check is `check` and every pre.
5. place_v2_version_run.py:124 and place_v2_grid_run.py:206, :322, key tree_one_commit_clean_eval = one commit over
   the pre readings, status empty at pre and at post, same tree or tree rule at pre.
6. place_v2_version_run.py:209, same report line: "eval/ counts by the tree rule ...: True" (the pre readings).
7. gain_place_v2_e7.py:406, printed in placement-v4's verdict report (line 111): "every wave counting by a tree
   check" = the pre reading's field in the run's tree record (gain_place_v2_e7.py:149).
8. gain_place_v2_e7.py:47, same report (line 189): where the placer and the router run from; names no reading.
9. place_v2_tree_rule.py:6 (docstring; checksum recorded; printed nowhere): "rec.py at each wave" = each pre.
10. Floor and bar (noise_place_v2_e7.py, scoreboard/noise/): no sentence on a tree or archive check at a wave.
11. Notes: pcb-t27j "status empty at every wave" (both readings hold the status); pcb-jy5i "at every wave's pre
    check", "tree clean at each post" (= git status of eval/ empty), "blob for blob (rec.py ...)" (check and pre).

Says more than the recorder's post did:
12. The search recorders' docstrings, which quote my ruling of pcb-n4o3 step 0: runs/referee/joint-search-v2-place-v2/
    rec.py:7 and :9, copied to joint-search-v3-place-v2/rec.py:18 and :20: the tree rule and the search's archive
    "at every pre and post reading". The post never held either. The same files already say so (v2 :104-106,
    v3 :119, written during run 1) and the full readings of section 2 are how the ruling was met from wave 6 of
    run 1 on. No report prints these lines. Both files are run tools outside git; v2's made published runs.

Outcome: corrected in a generator 0; erratum lines 0 (no published report holds a sentence that says more);
"says no more" items 1 to 11; item 12 not edited, corrected in its own file since 2026-10-12. Published files are
untouched (git status shows one changed file under scoreboard/: the release plan, by the paragraph of section 5).

## 4. Does a verdict rest on the missing reading? No.

- Floor and bar on place-v2 (the grid's 3 runs): the grid packing is eval/ code; eval/ after each last wave is the
  release tree (status empty, commit written). The pinned router's tree passed again 1 to 71 minutes later.
- placement-v4 against the grid bar: as above for eval/ and the pin. The placer's tree has no reading after run 3,
  but what it produced is checked directly: the placed boards of runs 2 and 3 equal run 1's by sha256 on 35 of 35
  (read again today from the rows), and none of the 157 stored full readings names a failed archive part.
- joint-search-v2 (pcb-n4o3, outside the three tasks named): a full reading after every last wave.
What stays unrecorded: for the six grid and placement-v4 runs, a reading of the archives right after the last wave.

## 5. For the new release's waves

Paragraph "WAVE READINGS FOR S6 AND S8 TO S10" in scoreboard/reports/2026-10-13-track-width-release-plan.md: every
post repeats the pre reading's full check; a failing one sets the wave aside; report generators stop on a post that
lacks it; S6's tests must fail on the e7 shape. No recorder was changed now: the new waves load none of the e7
recorders (each stops on a tree whose eval/VERSION is not e7), so the change belongs to S6's successors.

## Files and limits

runs/referee/pcb-kjca/: scan.py (hits.tsv, groups.txt sha256 443e3172...), facts.py (facts.json edcbda1e...,
table.tsv ec246182...), placed.py (placed.json). scoreboard/tests after the last edit: 550 collected, 549 passed,
1 skipped, 0 failed (509 at the lead's count plus 41 in three test files added since). Limits: git status does not see ignored files under eval/; the
`check` label of a record keeps its last call only; "passing" for a later reading means its archive parts.
