---
name: plan-learn-bet-to-window-critic
description: E384 closed plan-choice learning (only Aleste no-trunk 5335 mm passes 1000 mm); learn bet moved to a window critic scoring copper without the designer (E386)
metadata:
  type: project
---
E384 (11-05) split lost side-by-side mm: Aleste no trunk 5335 / lay short 3048 / FR 387; karabas 32/940/306; P8000, PSLab had no stored v61 plan. No plan choice reached >=1000 mm on 2 boards, so plan-choice learning is closed (after E365-E381).

**Why:** a learned model needs headroom in a measurable label; the section score (E385) gives many window rows per board, but it needs the designer layout, which test boards lack.

**How to apply:** learn bet = E386 critic (our copper only -> s_vias, s_sbs per 10 mm window; 5 board folds vs a hand rule; gate +.10 Spearman on both + worst-3 hit >= 50% of boards). If it fails, don't return to plan choices; look at "no trunk" as a core coverage bug. Section score only stored worst5 per size before E386 (needs --dump-all). No sklearn in pyproject: numpy/torch only. See [[plan-learn-choice-headroom-exhausted-corridor-oracle]].
