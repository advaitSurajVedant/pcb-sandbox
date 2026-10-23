---
name: bundle-core-kit
description: pcb-yca1 bundle-core v1 SCREEN LAUNCHED 10-23 04:41 (job e11-bc1-screen-20261023-044108); kit fix 1 + pending-line waiver in FIXES.md; NEXT stop check after r1
metadata:
  type: project
---
PART 0 of pcb-yca1 DONE 2026-10-23 03:54 PDT; screen LAUNCHED 04:41 PDT (cycle 20261023-035804-c1):
job e11-bc1-screen-20261023-044108, runs bundle-core@v1-e11-r1..r3, router a43e6a07, release 88a24b80.
Kit in runs/referee/pcb-yca1/ (frozen.sha256, 15 files incl. cfg/plan/specs/job.txt/waiver1.json).

Before launch: FIX 1 (make_plan read v40's command from bundle-core.json at da9944fc; selftest_plan hid it by
swapping CAND_FILE) and WAIVER 1 (builder registered without the registry/pending.txt line; gate_waiver1.py passes on
exactly that problem; builder bead pcb-7b3r adds the line). Both in FIXES.md.

**Why:** a self-test that swaps the constant under test cannot catch a bug in that constant's use; the first real
call is the test. A gate check that no number depends on (ADR-0004 amendment) can be waived only by a written wrapper.
**How to apply:** poll step: from the root `sha256sum -c runs/referee/pcb-yca1/frozen.sha256`, then stop_check.py once
runs/eval/bundle-core@v1-e11-r1/dev-v2-rs2 exists (06:23: 31/56, 06:56: 37/56, 07:10: 47/56, 07:31: 52/56 in runs/wt/e11-bc1-screen/runs/eval/...; pace uneven, count folders with ls -d */); read = read_core.py + an add-on listing boards
whose BUNDLE_CORE_SUMMARY says req "proxy" or has no req (lead's 035804 note, no kit change). evaluated.txt line
"bundle-core@v1 a43e6a07" only after pcb-7b3r's pending line. Kit is e11 only. Rows hold no net names.
Under eval.run_suite the input is <run>/<board>/s0/input.kicad_pcb (builder's ids.py fixed the lookup in v1).
Related: [[v46-screen]], [[pin40-move]].
