---
name: plan-registration-of-search-candidate
description: PLAN that orders the registration of a search candidate scored as a placer, plus its Referee run in the same cycle; what to check before writing the two specs
metadata:
  type: feedback
---

When a candidate is a search that calls the router itself (joint-search-v2: 2 routers per board), write the registration step and the Referee's run together, from these checks.

**Why:** the builder's table ran 2 boards at a time; the Referee's stored runs use `--jobs 4` on 16 CPUs (meta.json `.jobs`, `.cpus`), so 8 routers run at once and a budget-bound state 0 (motor 259 of 275 s) can be killed. In place_suite a cap hit is a P0 failure even if OUT exists (docstring), which is a T0 failure and never a gain. `better(a, None)` is true in place_search.py: a killed state 0 loses to an incomplete trial.

**How to apply:**
- Registration step = no code change (`git diff --stat C -- router/search router/place` empty, C = `git log -1 --format=%h -- <dirs>`), the whole suite at the Referee's jobs count in a new `--out` folder, a time mark under the cap (290 of 300 s), the scorer's routing on changed boards against the candidate's lowest stored T2, and the command once through `eval.place_suite` with a run id starting `builder-`.
- Referee wave sizes: per board placer stage + scorer routing + scoring must fit one 600 s call; read both times from the stored rows (`.placer.wall_s`, `.router.wall_s`) and the builder's table; put the two longest boards last in calls of 2; "cut twice = note, lead plans a job".
- The Referee's bead carries a guard on `jq .version` of the candidate file instead of a dependency, so it can be created before the registration.
- Two comparisons, named: A against the suite's champion bar (line_gain), B against the search's own state 0 (ledger only). Reuse an open verdict bead's RULE block by reference.
- Budget: this PLAN cost about $2.2 of 4; the three specs as Write files + one `bd update --body-file` / `bd create --body-file` call (notes survive a body replace). STATUS at 60 lines: merge two Next bullets before the head + cat + cp.
- rg with `-o` and a quoted regex holding `|` inside a pipeline asks for approval: one plain `rg -n -o "word[^|]{0,300}" file | cut` per call passes.
