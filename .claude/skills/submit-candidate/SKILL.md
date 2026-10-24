---
name: submit-candidate
description: Register a router, model, dataset or recipe as a candidate for Referee evaluation, with its map and run card. Use whenever an experiment produces something that might be promoted.
---
1. Its map first: `python3 tools/lab.py version add <line>-v<N> --parent <id> --exp E<n> --summary "..." --stages
   <file>` (your brief says how). The Referee scores versions with a map; the owner sees the map on the dashboard.
2. Write registry/runs/<run-id>.json following registry/SCHEMA.md (commit, config, dataset, seeds, budget used, outputs,
   hypothesis), plus "experiment": "E<n>" and "version": "<line>-v<N>". Check it parses:
   `python3 -m json.tool registry/runs/<run-id>.json > /dev/null`.
3. Put the artifact under registry/<kind>/<id>/ and reference the run card from it.
4. Append the candidate id (<line>-v<N>) to registry/pending.txt (one id per line).
5. Leave the code it depends on in the working tree and never run git commit: the driver commits your step when it
   ends, and the Referee evaluates that commit. In the run card, commit is the HEAD you started from.
6. Report: candidate id, experiment, what changed against its parent. Never report scores: the Referee produces them.
