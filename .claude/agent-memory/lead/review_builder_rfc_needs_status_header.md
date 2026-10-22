---
name: review-builder-rfc-needs-status-header
description: A builder-filed RFC without the title/author/status header is invisible to the session hook's open-RFC count; at REVIEW add the header and the lead's plain "In short" with a pick
metadata:
  type: feedback
---
A request another role files in comms/rfc/ may lack the `title:/author:/status: open` header; the session-start hook
counts an RFC as open only if "status: open" is in its first 400 characters (it said "open RFCs: 0" with the builder's
pour RFC filed). At REVIEW: Edit the header in, put a lead plain-words "In short:" paragraph first (options with
gains/costs, my pick, what happens with no answer), keep the filer's text below under "(as filed)", and add one
[human] line in STATUS.md.

**Why:** 2026-10-21 c173011, the builder's pour-zone RFC (an added zone fails T0) had no header and an "owner/lead"
question; goal-contract/evaluator questions are the human's.

**How to apply:** any REVIEW where a handoff names a new RFC: `head -4` it before trusting the open count. Related:
[[review-last-line-parks-ask-human-with-default]].
