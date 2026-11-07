---
name: plan-builder-autopsy-json-trailing-text
description: Builder run autopsy.json files (e.g. runs/builder/e408/run/<board>/) can hold a JSON object plus trailing text; json.load fails, raw_decode works; sandbox refuses shell for-loop $vars
metadata:
  type: project
---
Reading a builder job's per-board autopsy.json at PLAN: json.load fails with "Extra data" on boards with opens (E408 P8000, PSLab, 11-07); the first object (`json.JSONDecoder().raw_decode`) has opens, classes, kicad_unconnected.
**Why:** the launcher writes autopsy stdout, which appends a text summary after the JSON.
**How to apply:** use raw_decode in one python -c loop over boards; the sandbox refuses `for b in ...; do ... $b` shell loops ("variable can't be checked"). Reading the gate numbers at PLAN let the spec say "gate missed, name the failing part" instead of a blind gate read ([[plan-gate-on-end-result-not-tool-count]]).
