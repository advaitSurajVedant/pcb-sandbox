# Handoff: pcb-mrxc step 3, record (cycle 20261015-051844-c1), referee

e9 RECORDED; the six runs are planned and dry-run, NOT launched (builder job fpxu-fast-20261015-052728 still running
at ~05:45; also gpu-run refuses while eval/RELEASES is uncommitted). ~45 calls.

## Done
- `find eval -name .claude`: none. eval/ clean before the edit; c6588b2..HEAD changes only eval/VERSION (ab2f80c).
- eval/RELEASES: lines e9, dev-v2-rs, place-v2-rs, each `ab2f80c... ab2f80c... comms/rfc/2026-10-15-e9-release.md`.
  Release commit = ab2f80c (not c6588b2): it is the approved tree AND holds VERSION e9; c6588b2 still reads e8, and
  aa_runs checks meta evaluator = the release commit's VERSION.
- Guard: scoreboard/tools/e9_tree_rule.py (e8's shape; content = ls-tree ab2f80c eval/ minus RELEASES, 1001 files,
  e9_tree_content.json sha256 d4f60031...); scoreboard/tests/test_e9_tree_rule.py 4 pass. Working files pass now.
- test_e8_tree_rule::test_the_e8_tree_guard_passes_on_HEAD was RED since e9 code was committed; now it skips when
  HEAD's newest eN line is not e8. It stays red until this step is committed (HEAD's RELEASES still ends at e8).
- Plans (runs/referee/pcb-mrxc/s3/make_plan.py): specs/fr-keepout-v{21,23,25}-e9-r1.json from each version's own
  candidate file at f5d8428 / 4e90a05 / 61c105b (cpu_wrap prefix); place.json = three place_release.py argv lists
  (grid; placement-v4 c28ee7c with its registered command; joint-search-v2 4caa5f9 with its command as registered at
  e1d8e17, equal to HEAD's command_v2; R14), --jobs 4 (as the e7 place-v2 runs), --cpus 8-15,24-31. Both commands
  equal the stored e7 runs' meta key byte for byte. Dry run: devdry.json (release ab2f80c, a dry copy only, never
  launch it) through `aa_runs.py --dry-run`: 0 problems.

## Next (step 3b: launch; first call the status check, nothing else before it)
1. `tools/gpu-run --status fpxu-fast-20261015-052728`: no exit_code yet -> 3-line handoff, stop.
2. `python3 runs/referee/pcb-mrxc/s3/make_plan.py dev HEAD` (writes dev.json naming HEAD = the commit with the e9
   line), then `... make_plan.py gate HEAD` (must print ok true), then
   `uv run python eval/jobs/aa_runs.py runs/referee/pcb-mrxc/s3/dev.json --dry-run`.
3. Bare: `tools/gpu-run e9-dev uv run python eval/jobs/aa_runs.py runs/referee/pcb-mrxc/s3/dev.json` (3 runs, one
   board at a time, about 4-5 h). Edit nothing under eval/ while it runs.
4. After it ends: the place runs one job each, in place.json order: `tools/gpu-run e9-place-<k> <argv>` (argv from
   place.json; quote the --cmd value). Check runs/eval/<run_id> is absent first.
5. Step 4: tables per suite (clean per size band, mean T2, counted errors), rows read only after the e9 guard reads
   ok on each run's tree.
