---
name: plan-bash-heredoc-dollar-parser-skip
description: A Bash call chaining sed with escaped "\$" plus a heredoc failed whole with "Parser skipped input between top-level statements" (nothing ran)
metadata:
  type: feedback
---
A Bash call that chained `sed -i 's/...\$49.../'` with `cat > file <<'EOF'` was refused before running ("Parser skipped input between top-level statements"); none of its parts ran (PLAN 11-07 15:52).

**Why:** the sandbox's command parser rejects some mixes of escaped dollars and heredocs; the whole call is dropped silently except for that line.
**How to apply:** for handoffs, checklists and small STATUS edits use Write/Edit, not heredocs in Bash; after that error, check each output file before going on.
