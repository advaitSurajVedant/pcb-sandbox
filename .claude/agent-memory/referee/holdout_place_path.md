---
name: holdout-place-path
description: Hidden-test path for placement versions (pcb-82go): where the patch and stand-in live, why convert() alone fails P0, how many boards the filters keep, what plumbing must still show
metadata:
  type: project
---

The hidden-test path for placement and joint-search versions is a patch, not released: runs/referee/holdout-place/
(design.md, holdout-place.patch, test.md; make_patch.py [--tests] rebuilds the patch from the detached worktree tree/;
standin.py run <dev-pool ids> / check runs it outside tools/holdout). The release request is filed (2026-10-11,
comms/rfc/2026-10-11-holdout-place-path.md, name h1 beside e6 and p1, letters A/B/C, default A; lead task pcb-0zeq).
After an "accepted": step 1 = git apply the patch, eval tests and canaries in the main tree (the release commit);
step 2 = the RELEASES line, then `tools/holdout plumbing` as a bare command. Check first that the patch still applies.

- **A request that names eval/VERSION must not name a higher eN.** tools/pcb release_in() offers the highest
  `\be[0-9]+\b` of the text above the release in force, and the dashboard's approval writes it into eval/VERSION
  (that made the e6/e7 letter of 2026-10-10). **How to apply:** before filing, run
  `grep -oE '\be[0-9]+\b' <rfc> | sort | uniq -c`; name another request's release by its file, not by its eN.
- **Plumbing will probably keep no board:** 3 pool-like boards at 4.4 % = 1 chance in 8 that one stays; exit 5 comes
  before a placer or the pin runs in the sandbox. Then ask the human for plumbing boards from place-v1 (their file).
- Stage counts for scaling (data/manifests/place-v1.json filter_counts): 779 pool, 139 pass the static filters,
  59 pass P0 on the human placement, 34 kept. Of 209: about 37, 16, 9.

- **convert() is not the suite's whole build.** eval/place_v1_make_input.py saves the reference once; place-v1's files
  also went through the builder's scripts/place_canon.py (canon: input and reference saved once more; fixpro: project
  file of the raw board's first save). Without both, P0 fails the human placement on layer names on every board.
  **Why:** the p1 release froze convert() only. **How to apply:** any path that converts boards afresh (hidden test, a
  new placement suite) needs finish() from the patch, and a release that names it.
- **Converted boards are not byte-reproducible.** Fresh uuids at each conversion; on some boards another footprint
  order and other uuids in fixed.json. Compare readings (P0, T2 per board-side), never sha256, against stored rows.
- **The filters keep about 4.4 %** (34 of 779 pool boards): about 9 of 209 hidden boards, not 40. Only the keep rule
  routes. The grid has no placement on 8 of 34 place-v1 boards in each A/A run.
- **Patch without an eval/ edit:** `git worktree add --detach <runs dir>/tree HEAD`, new files by
  `git diff --no-index -- /dev/null <file>`, `git apply --check` against the main tree. test_p1_release fails on a new
  eval/ file until it is exempted (HIDDEN in the patch). Reading a file inside the worktree with Read loads its
  CLAUDE.md and rules again: edit it with a script and rg instead.
- **Open until plumbing (after the release commit, its own step):** tools/holdout plumbing's 3 small boards may all be
  filtered (exit 5, no verdict); joint-search's own `uv run` for the pin (router/search/place_search.py) with no
  network. pytest here runs at -qq: no count line in a captured log; add -rs for skip reasons.

Related: [[holdout-plain-commands]], [[place-v1-release-material]], [[p1-scorer-release]]
