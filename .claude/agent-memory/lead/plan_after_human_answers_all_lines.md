---
name: plan-after-human-answers-all-lines
description: PLAN when the human answered several [human] lines at once and applied tool patches; budget and Bash forms that cost me turns
metadata:
  type: feedback
---

When the human's answers arrive as "[answer from the human ...]" lines under my [human] lines (no From-the-human section), read them with `sed -n '45p;58p' STATUS.md`, keep each answer verbatim in the new Next with an indented "[reply from the lead]" line, and never start those lines with "- [human]" (that marks an open question).

**Why:** PLAN c20261011-172103 had 5 answers and 2 applied tool changes; I spent $1.1 of $4 on reading before the first write, and one turn with 6 Writes cost $0.57.

**How to apply:**
- A letter written in STATUS.md does not change the request's status line: append a marked lead note with the letter verbatim and its commit (`git log -S"<words>" -- STATUS.md`) to the request.
- An applied tool patch: `git apply --reverse --check <patch>` at HEAD + `git show <commit> --numstat` + sha256 prefix = one call.
- An accepted option that means an evaluator change: read the request's own "If accepted" paragraph first; mine promised a second request with the diff, so the Referee task is that request, with no eval/ edit.
- No eval/ edit while a hidden-test job is live (tools/holdout runs code as committed, main tree): order eval/-free Referee steps beside it. See [[hidden-test-planning]].
- Long specs go to a file under comms/plans/ and `bd note <id> --file <path>` points at it; `bd create --body-file`.
- Refused or broken Bash forms: a `for` loop with a variable ("Contains simple_expansion"), awk with a braces program ("requires approval"), `echo ==` in zsh. Put the bead id in files with a placeholder and one literal sed afterwards.
- A MIXED trial word: decide by reach arithmetic first; the step I order must be able to end the block (words with fixed consequences, control = the route move with an empty rip set, one stored state 0). See [[review-trial-inside-pin-range-and-request-prediction]].
