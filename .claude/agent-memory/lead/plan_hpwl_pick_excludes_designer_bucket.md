---
name: plan-hpwl-pick-excludes-designer-bucket
description: Generator search picks by lowest HPWL all fell in one bucket (E591 sep 4 mm) while the designer's known-good layout sat outside it (sep 9.9, HPWL 4446 v 3100-3800); read plan.json before launch and stratify the pick
metadata:
  type: project
---
Before launching a candidate search, read the pick list against the falsifier's own parameters. E591 (12-06): the
builder's 12 picks were all sep 4.0 mm because lowest HPWL wins; the designer's arrangement (FALS) is sep 9.9 mm with
higher HPWL, and the generator's range stops at 8. Re-picked 6 sep 4 + 6 sep 8 (3 V + 3 H each) in the launch bead.

**Why:** HPWL is not a route predictor; a 3 h job judged only tight layouts would read "all > 25" as a failed idea
when the failed part was the pick rule.

**How to apply:** at the launch PLAN, one `plan.json` read: group picks by each generator parameter; if one value
holds all picks or the falsifier's bucket is absent, stratify. Preset "falsifier OK, all candidates fail" = the pick or
space failed, not the idea. Also: a rows file can mix rows from a crashed earlier job (E590 FREE-state0 18:48 v relaunch
19:14): check row times against the launch stamp before saying "all from the rerun". See [[plan-job-eta-from-row-times]].
