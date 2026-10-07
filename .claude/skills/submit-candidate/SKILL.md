---
name: submit-candidate
description: Register a router, model, dataset or recipe as a candidate for Referee evaluation, with its run card. Use whenever an experiment produces something that might be promoted.
---
1. Write registry/runs/<run-id>.json following registry/SCHEMA.md (commit, config, dataset, seeds, budget used,
   outputs, hypothesis). Check it parses: `python3 -m json.tool registry/runs/<run-id>.json > /dev/null`.
2. Put the artifact under registry/<kind>/<id>/ and reference the run card from it.
3. Append the candidate id to registry/pending.txt (one id per line).
4. Commit the code the candidate depends on, so the Referee evaluates exactly what you ran.
5. Report: candidate id, hypothesis, expected tier effects. Never report scores: the Referee produces them.
