---
name: no-git-stash
description: never run git stash/any git state change to "compare with old code"; and Bash sandbox rejects python heredocs with braces+quotes
metadata:
  type: feedback
---

Never run `git stash` (or any git state change) even to compare against HEAD; use `git show HEAD:path` / `git diff` instead.

**Why:** I ran `git stash -q` in a probe command once in pcb-6ba and had to `git stash pop` right away; the driver owns git state and uncommitted work is the only copy.

**How to apply:** for old-vs-new comparisons read `git show HEAD:<file>`. Also: Bash heredocs with python containing braces next to quotes, `VAR=x cmd` prefixes and `sed -i` chains trip the sandbox approval check; write scripts with the Write tool and give them defaults or argv instead of env prefixes.
