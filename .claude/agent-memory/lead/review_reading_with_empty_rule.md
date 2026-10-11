---
name: review-reading-with-empty-rule
description: REVIEW of a measurement whose pre-fixed rule selected no board (aa2 load window, 2026-10-10); how to word the lead's reading; cutting STATUS by parts
metadata:
  type: feedback
---

A count in my spec that picks boards by a threshold can select nothing; then the reading that "holds" on it tested
nothing. On 2026-10-10 (pcb-y6d) my count c was "window boards within 10 s of the 300 s budget": 0 boards, because
the frozen router stops by itself at about 275 s (candidate.log: total_s + fallback.end_left_s = 275) and budget-bound
boards end at 232 to 261 s wall. The Referee followed the rule (reading S) and added a wider list (within 60 s, fixed
before the rows were read) on which the letter gave D for 2 boards, and asked which list c means.

**Why:** a reading written as "S" on an empty list looks like a check that passed. The human reads STATUS, not the
spec; the stakes there were a noise floor and a champion bar.

**How to apply:**
- PLAN: run the selecting jq before fixing a threshold in a spec and write the count it selects into the spec
  (as with "window boards: 22 by my jq"). A threshold tied to the budget uses the router's own stop, not 300 s.
- REVIEW: say plainly that my rule selected nothing and that it was my error; take the list that tests what the
  spec says the count was for, if it was fixed before the rows were read; report the letter of the rule on it even
  when it is the less convenient one (D), with its base rate (the same test named run 1 on 1 of 5 boards) and what
  it neither shows nor rules out. Keep the spec's consequence as written (no number changed, no run ordered, the drop
  is the human's): a line "FOR THE HUMAN" under Risks with the default and what the other choice changes, a bd note
  on the bead that waits; no RFC when I propose no change.
- Recount cheaply: the noise file's .boards is an object (to_entries); rows key is .tiers.T2_legal_completion and
  .tiers.clean_pass; `end` is a jq keyword (a bare `{end}` fails); a job record's runs have started / finished /
  wall_s / rows / censored / load_start / load_end.
- STATUS by parts: Write the new lines into runs/lead/st-a.md .. st-d.md, then one command of head -n / tail -n
  pieces and cat into runs/lead/st.new, wc -l -c, rg -c "^## ", cp. Old text stays reachable by a line
  "the Now text before this REVIEW: git show <commit>:STATUS.md". STATUS was 30.6 kB in 59 lines (every session
  start prints Now and Next); the token report of that day had the lead at 119 of 203 USD list price.
- The daily token report check is `rg -il "token.report" comms/handoffs/lead/<today>-*` (playbook
  review-nothing-scored-8); `rg -l token_report` misses it and I ran the report twice.

Related: [[release-accept-version-bump]], [[review-noise-floor-step]], [[wait-plan-builder-measure]]
