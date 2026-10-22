---
name: plan-turn-budget-raw-rows-go-to-beads
description: PLAN stays under ~40 turns: questions needing raw eval rows, logs or code go into the next bead's PART 1, not into PLAN; playbook plan-window-step
metadata:
  type: feedback
---
PLAN hit the 60-turn cap in 3 of 5 cycles (Oct 15-16; supervisor pcb-1cua): about half the calls were my own reading of raw eval rows, candidate JSONs and code, which the Referee often re-ran anyway.

**Why:** a cut PLAN loses its last item (memory) and costs ~1.6 USD; the analysis belongs to the role that owns the files.

**How to apply:** in PLAN, read only STATUS, handoffs, ops report, bd, ledger cells (cut -c). Any "why does X stop / which boards flip" question becomes PART 1 of the builder or Referee bead (table from stored files, run folder named). Follow playbooks/_inbox/plan-window-step.md (PLAN c20261016-014019 took ~22 calls; c20261016-041406 ~13). A job that ENDED with no Referee verdict yet is the same case: don't read its out.log rows, append "ended exit 0, verdict now, then the next launch" to the Referee bead and write the yes/no consequence for REVIEW into Next. Avoid `$(...)`, loops, quoted braces in Bash (guard refuses); use a script file. The guard also refused (c20261016-200953) awk with a quoted program, mkdir+printf, and a `python3 script && git diff && bd update` chain: write scripts with the Write tool and run each write-type command (script, bd update) as its own call. Specs as files under runs/lead/<cycle>/ + `bd create --body-file`. Memory update last. Also refused or broken (c20261016-210220): any `$var` (even a for-loop's `$f`; use `xargs -r`), and a bare `==` word (zsh `=` expansion: "= not found"; separate outputs with `echo '--'`). `$TMPDIR` counts as `$var` too: compare two results.jsonl with one inline `python3 -c` (rows: `.tiers.clean_pass`, `.tiers.detail.unconnected_legal`, `.tiers.T3_drc_errors`; c20261021-193102 took 13 calls). A carry-over PLAN (no event, specs already written) takes ~20 calls: poll jobs, count rows (`wc -l`), one bead note, Next, handoff.
