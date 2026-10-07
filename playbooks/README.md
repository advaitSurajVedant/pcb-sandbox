# Playbooks: procedural memory

A playbook is a short, verified procedure, so no agent has to work the same thing out twice.
Managed with tools/pb.py; the active ones for your role are listed at every session start.

    _inbox/   drafts written right after a verified success (any role)
    active/   promoted by the lead after a successful reuse
    archive/  retired: superseded, or more harmful votes than helpful ones
    stats.json  uses / ok / fail per playbook (tools/pb.py used <name> ok|fail)

Format: frontmatter (name, description, roles, created, verified_by), then When to use / Steps / Verify /
Pitfalls. Every bullet has an id and counters, `- [<name>-3] (+2/-0) ...`, and agents vote on the bullets they
relied on (`tools/pb.py vote <id> up|down`). Curation edits bullets in place. Whole-playbook rewrites lose detail
(the "context collapse" measured in ACE, arXiv 2510.04618).
