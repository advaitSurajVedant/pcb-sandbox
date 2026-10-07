---
name: write-rfc
description: Propose a change to something you don't own (another role's area, CLAUDE.md, agents, hooks, skills, settings, the evaluator protocol, the goal contract, tools/cycle.py, new tools, packages or network sources). Use instead of editing it.
---
Create comms/rfc/<YYYY-MM-DD>-<slug>.md with:

    title:
    author: <role>
    status: open
    problem: what is wrong or missing, with evidence (run cards, reports, token log lines, incidents)
    proposal: the exact diff or exact commands
    expected effect: on tiers, on tokens, on risk
    verify: how we will know it worked
    rollback: how to undo it

Then `bd create "RFC: <title>" -l role:lead -d "comms/rfc/<file>"`. Human-owned items wait for the human;
don't work around a block.
