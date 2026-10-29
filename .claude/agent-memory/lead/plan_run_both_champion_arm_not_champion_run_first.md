---
name: plan-run-both-champion-arm-not-champion-run-first
description: Run-both harness's "v40 arm" was not plain v40 (other threads/rules; E203 flypi 0.903/9 err vs plain clean) — make the arm the champion's exact call, run it first, challenger only where it is unclean
metadata:
  type: feedback
---
In a run-both / pick-the-better version, the "champion arm" inside the harness can silently differ from the champion
(E195, E203 step 2: 1 thread, own rule handling; beast-phat 9 errors, flypi 0.903 done/9 errors where plain v40 is clean
in the Referee's runs). Then the version loses champion-clean boards for a reason that is not its idea.

**Why:** three run-both versions (v54, v55/v56, v58 check) lost or nearly lost the same small boards; each time the
pick or the arm settings were the part that failed, not the challenger route.
**How to apply:** spec the arm as the champion's exact entry point/env/threads/rule files (builder writes both command
lines to a diff file), run it FIRST, and run the challenger only when the champion arm ends unclean; switch only if shorts
and errors do not rise. Pre-rule GO = champion arm clean and picked on the champion-clean check boards. Unclean boards
then get up to 2x time: ask the Referee to report runtime per arm. See [[plan-run-both-pick-keys-vs-score-check-e182-json]].

Correction (E203 step 3, 10-29): the step-2 "arm differs" numbers came from the builder's CHECK SCRIPT, which left off
the candidate's flags (both arms bare routers), not from the arm. So before blaming a harness arm, ask the builder to
diff its check command against the registered candidate command. The run-first design (v58) still stands.
