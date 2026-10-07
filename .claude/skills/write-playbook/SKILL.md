---
name: write-playbook
description: Turn a procedure you just completed and verified into a reusable playbook draft, so no agent has to work it out again. Use after a successful multi-step procedure that is likely to recur (setup, conversion, evaluation, job launch, a debugging recipe).
---
Rules, from what has been tested (Agent Workflow Memory, ReasoningBank, ACE, SkillsBench):
- Only from a success verified in this session. Playbooks written before doing the task made agents worse.
- One procedure per playbook, aim for 60 lines or fewer (lint fails above 80), commands copied exactly from what
  worked.
- Prefer one script in your area (scripts/, router/, eval/) plus a short playbook that calls it over many prose steps.
- Record the pitfalls you hit; failures teach as much as successes.
- Bullets carry ids and counters (`- [<name>-3] (+0/-0) text`) so later edits are small and targeted.

Steps:
1. Check for overlap: `tools/pb.py list --all`. If a playbook is close, add or fix bullets in it instead
   (`tools/pb.py next-id <name>` gives the next bullet id) and stop.
2. `tools/pb.py new <name> --roles <role[,role]> --task <bd-id> --desc "<when to use it, <= 200 chars>"`
3. Fill When to use, Steps, Verify and Pitfalls in playbooks/_inbox/<name>.md. Keep the frontmatter.
4. `tools/pb.py lint <name>` until it passes.
The Lead promotes a draft after any agent reuses it successfully (`tools/pb.py used <name> ok`).
