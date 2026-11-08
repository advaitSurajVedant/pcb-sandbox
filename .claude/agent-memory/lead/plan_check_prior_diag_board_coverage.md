---
name: plan-check-prior-diag-board-coverage
description: Before speccing a "why" diagnose, check whether an older diagnose output (e.g. E375 drop_split.json) already covers that board; E455 restated E438 and E375's split was Aleste-only
metadata:
  type: feedback
---
E455 (plan vs laid per bundle, karabas-nano) only restated E438 (chain_trunk never laid the bus mm). The "why" classifier
already existed: runs/builder/e375/drop_split.json (no_path / short_blocked / laid_group_but_net_missing) but it covered
Aleste bundles only. So E456 asked for karabas with the same buckets plus the designer-ribbon rejection test.

**Why:** diagnose lever is 142 in a row without a gain; a step that restates an old split burns a builder step.
**How to apply:** before a diagnose spec, one ls/rg of the prior exp's runs/builder/e<n>/ outputs for the target board;
if covered, go straight to the rule-level question (which check rejects the designer's shape, [[plan-located-miss-vs-failed-oracle-check-rule]]).
