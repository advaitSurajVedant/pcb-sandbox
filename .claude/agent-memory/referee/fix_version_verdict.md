---
name: fix-version-verdict
description: How the verdict of a fix version with a FIXED re-run set went (fr-keepout-v22 under e7, pcb-fq8p closed) - the four-step tool to copy, the result, and why line_gain yes and rule A inconclusive can both hold
metadata:
  type: project
---

fr-keepout-v22 under e7 against v21's e7 bar (2026-10-11): line_gain YES (rule 1 +.0138 on dev-v2, needed +.0100;
rule 3: 4 treated boards up by .10 in both rows), rule A INCONCLUSIVE. No promote, no hidden-test call,
champions.json untouched, the pin stays v21. About 40 tool calls, nothing routed.

**Why:** rule A's condition 2 needs the clean-share interval's lower end at 0 or above. Against a 3-run bar a board
clean in 1 or 2 of the bar's runs counts as a fractional loss when the candidate's row is not clean, so two untreated
flip boards (deskbot, hm-mod-rpi-rtc) plus one treated board that lost a connection (cat-trainer) gave -.0536. A
single champion run has 16 clean boards against 16, 18, 18. Computed later (pcb-7yts): every single v21 run fails
condition 2 the same way on dev-v2, see [[rule-a-null-champion]].

**How to apply:**
- Copy scoreboard/tools/verdict_v22_e7.py for the next version whose re-run set the bead fixes (named boards plus
  rule 3's falls): steps `rules` (reading rules into the draft + rules-hash.json), `falls` (first rows only, written
  once), `verdict` (opens second rows only after falls.json), `report` (refuses if the summary moved). It imports
  the arithmetic of verdict_rerun.py and sets VR.CFG to a small dict. See [[bar-pairing-rerun]], [[fix-version-launch]].
- Under e7 the main tree's eval/ IS the release (only eval/RELEASES differs from fdd5eef): import eval.compare from
  the main tree after checking `git status -- eval` and `git diff --name-only fdd5eef HEAD -- eval`; no worktree.
- Decide before the first tier what a ONE-row board may show (here: nothing that needs confirmation; a lost clean
  status blocks rule 2) and what happens to a fresh-row board that falls; flag these as the Referee's own clauses.
- Closing check = runs/referee/fr-keepout-v22-e7/verify.py: the quoted figures again from raw rows without the
  verdict module, the strings looked up in the .md, and --selftest showing a wrong expectation is reported.
- compare.group_rows returns tiers dicts, not rows. A python heredoc in Bash is refused: use Edit for file patches.
- load_window.py works on a stored run long after (file times kept); a fresh-row board can sit in the window list
  while its stored row is unused: count it apart.
