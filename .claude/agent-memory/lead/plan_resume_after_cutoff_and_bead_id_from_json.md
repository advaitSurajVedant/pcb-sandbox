---
name: plan-resume-after-cutoff-and-bead-id-from-json
description: PLAN resumed after a usage-limit cut; the apply script had taken a new bead's id from the first pcb- regex match of bd create --json, which was an id quoted in the description
metadata:
  type: feedback
---

Take a new task's id from the parsed JSON of `bd create ... --json` (the `id` field), never from the first `pcb-...` regex match of its output; and assert `bd show <id>` has the new title before writing the id anywhere.

**Why:** at PLAN c20261012-130027 my apply.py matched `pcb-[a-z0-9]{2,6}` on the create output; the JSON printed the description before the id, and the description quoted pcb-mh3e (the closed first step). The script then wrote pcb-mh3e for the new task pcb-no12 in STATUS (3 places), the ledger (3), two Referee task notes, and set the scoring task's dependency on a closed task, so that task stayed ready. The run was cut by a usage limit right after, so nothing printed the mismatch; the resumed session found it only because `bd ready` listed a task the Next section called blocked.

**How to apply:**
- In any apply script: `bid = json.loads(out)["id"]` (or `[0]["id"]`), then `assert show(bid)["title"] == TITLE`.
- On a resume after a cut ("partial changes are in the last commit"): do not redo the reading. `git diff HEAD~1 HEAD --word-diff=porcelain -- STATUS.md comms/plans/methods.md | grep -E '^[+-]'` shows what was written; then compare three things: the plan folder's id file, `bd ready`, and the ids STATUS names. Check what is still missing in this order: dependency, task notes, handoff, memory.
- A correcting script does the bd calls first and the file writes last, with every anchor asserted to occur once, and leaves one clause of correction in Next and in the History line.
- Shell here: a heredoc in a compound Bash command fails ("Parser skipped input"), and compound commands with cat or awk ask for approval: write files with Write, read with Read, script the rest in python. See [[env-facts-for-planning]].
