---
name: review-release-request
description: REVIEW of a Referee's release request (options RFC) and of a builder count that feeds one of its options; plus a load burst seen from the REVIEW itself beside a live job
metadata:
  type: feedback
---

A release request is reviewed from its files, and what I add goes into the request as a marked lead note at its
end (comms/rfc/ is open to every role), never by editing its options or defaults.

**Why:** on 2026-10-10 (REVIEW c20261010-153610) the place-v1 request came back with a sixth option of the
Referee's own (the release's name: e6 + scorer p1, or e7), and its option 2B quoted the builder's "17 of 21" while
the same rows gave 18 under the other reading (pads of one net touching). The human answers by letters from that
file alone, so a count with two readings and the cost of each letter belong there, not only in STATUS.

**How to apply:**
- Recompute: board count (jq of the suite file), hashes (sha256sum), the pin line, `git diff --name-only <release>
  HEAD -- eval/ | wc -l`, and the Referee's check file by jq (its keys first: `map_values(type)`; a "16 files"
  sentence over a stored set of 15 = name the missing file and rg who imports it).
- An option the Referee added: read the code lines its default rests on (here publish.py's lookup by a line's
  first word) and rg every reader of the file it would change; write what each letter costs the plan (which
  stored rows run again, hours from the job record). Set no default against the implementer's.
- A builder count "pass if only X fail" hides a class rule: when the touching class splits (same net / different
  net), give both counts from the table's "other reason" column and the stored row of the board that flips. In the
  next spec the done-when names both.
- Load from inside a REVIEW: the second `uptime` can show a burst no step explains (13.7 two minutes after 1.4).
  Readings 10 s and 90 s later give its end (fit of the 1-minute value); `find <repo> -path runs/wt -prune -o -path
  .git -prune -o -type f -newermt A ! -newermt B` shows whether any repository process wrote then (none = the job
  itself or a process outside the repository; say so, name no cause). Folder names and times of the job's worktree
  give the boards opened in the window. Reading /proc/pressure/cpu asks for a permission; runs/state/load.tsv gets
  a line every 11 minutes, so the per-CPU answer is the next PLAN's. Related: [[load-beside-verdict-job]].
