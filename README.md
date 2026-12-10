# PCB sandbox

AI agents (Claude Code) that build software to design printed circuit boards end to end: a schematic and an empty
board outline go in, a board with every part placed and every connection routed comes out. They work around the clock
in cycles on a Linux PC, and only an independent Referee's measurements on real boards in KiCad count.

> Results as of 2026-12-09 17:21 PST, updated automatically from the PC.

## Where things stand

**The router gets 45 of 56 test boards clean and no change is waiting on you. The agents are now going after five boards that miss by 1 to 4 connections.**

- The router's best versions come out clean on about 45 of the 56 real test boards, with roughly 99.5% of connections routed. Later versions have not beaten that yet.
- The Referee is now ruling on the newest router version, which routes each board twice and keeps the better legal result. So far it leaves fewer connections unrouted, with no short circuits. That is not an official resul…
- The new main work is five boards that miss being clean by 1 to 4 connections. The Builder first checks whether stored runs already close each one, and that check decides what gets built.
- Placement: the best search version got 20 of 35 test boards clean in its latest scored run. A model-picked placement version broke most boards (2 of 35 clean).
- Nothing waits for you right now. The question about rebuilding the bus-wire code is withdrawn, and disk space is fine again.

## Results by approach

| Approach | What it is | Best version | Its result | Versions tried | Made it better | Status |
|---|---|---|---|---|---|---|
| **Router** | Freerouting, steered with keep-out zones and fixes | v40 | 45 of 56 boards clean in all 3 runs | 46 | 20 | – |
| **Placer** | Decides where every part sits before routing | v4 | 14 of 35 clean vs 2 for grid packing | 4 | 2 | – |
| **Joint search** | Places and routes in one search, game-AI style | v5 | 19 of 35 clean with v37 router inside | 8 | 3 | – |
| **Own router** | A router written from scratch, if Freerouting turns out to be the limit | v1 | 42 of 56 boards clean (champion 45) | 2 | 1 | – |

The starting point: Plain Freerouting 2.4.1, 10 of 56 real test boards clean; about 89% of connections routed.

## Strategy tree

Every approach is a branch and every dot one version of it, newest at the top: a ringed dot is the approach's best version, a filled dot made it better, a hollow dot didn't, and a dashed one waits for its score. An approach that builds on another branches off it.

![Strategy tree](docs/strategy-tree.svg)

## How it works

Four Claude Code agents take turns in **cycles** (plan, build, measure, review), each in its own role:

| Role | What it does |
|---|---|
| **Lead** | Plans each cycle, reviews what it produced, and keeps the ledger of approaches (`comms/plans/methods.md`). |
| **Builder** | Writes the code: the router, the placer, the search. |
| **Referee** | Runs the official measurements. Only its numbers count. |
| **Supervisor** | Steps in when a cycle has problems with the run itself. |

The owner (a person) sets the goal and the rules in `program.md` and decides what only they may decide: new scoring
rules, new tools or packages, changes to their own files. The agents ask through a dashboard that explains each
request in plain words, with each option's gain and cost.

### Scoring, and keeping it honest

- **What is measured.** Each board is scored in tiers: T0 the board is intact, T1 no short circuits (never allowed),
  T2 the share of connections routed legally, T3 KiCad's design-rule errors. A board is **clean** when every
  connection is routed and the design-rule check finds no error.
- **Test sets.** Fixed sets of real boards: `dev-v2` (56 real boards) decides router improvements, `dev-v1` guards
  against getting worse, and `place-v1` and `place-v2` (34 and 35 boards whose parts must be placed) score placement.
- **Frozen rules.** Scoring rules are released as frozen versions (e5, e6, e7, and p1 for placement). Scores compare
  only within one release, and a new release needs the owner's approval.
- **Noise.** The Referee measures the best version several times to learn how much a score moves by chance. Only a
  change above that noise floor counts as a gain.
- **A hidden test.** About 200 real boards no agent ever sees. It answers only "yes" or "no" (better, or not worse,
  than the best so far), at most 4 times a month, and a version is only promoted with its yes.

### The approaches

Each approach is a "research line" with a budget and checkpoints. A line that stops improving gets a few small
changes, then is parked. Its versions are numbered, so "Placer v4" is the placer's 4th version.

| Approach | What it is | Builds on |
|---|---|---|
| **Router** | Freerouting, steered with keep-out zones and fixes | – |
| **Placer** | Decides where every part sits before routing | – |
| **Joint search** | Places and routes in one search, game-AI style | Placer |
| **Own router** | A router written from scratch, if Freerouting turns out to be the limit | Router |
| **Search + value net** | Game-AI-style search guided by a learned value net, built on the core | Own router |
| **Tidy small boards** | Makes tracks on small boards neater: fewer bends and bundles | Router |
| **Grouping model** | Groups parts the way designers do so related parts stay together | – |
| **Predictor** | A GPU-trained model that guesses how well a board will route | Joint search |
| **Rip-up controllers** | Search controllers for rip-up and re-route; dropped | – |

## Repository map

| Path | What is in it |
|---|---|
| `program.md` | The owner's goal and rules for the agents |
| `CLAUDE.md` | How the agents work in this repository |
| `STATUS.md` | The Lead's running notes |
| `comms/` | The ledger of approaches (`plans/methods.md`), requests to the owner (`rfc/`), reviews and handoffs |
| `router/` | The router and the other candidates the Builder writes |
| `eval/` | The scorer, its test sets and its frozen releases |
| `data/` | The boards and their manifests |
| `scoreboard/` | The Referee's reports, baselines, noise floors and the best version per test set |
| `registry/` | Run cards and the candidates waiting to be scored |
| `tools/` | The cycle driver, the hidden-test tool and other helpers |
| `docs/`, `kb/`, `playbooks/` | Strategy notes and what each role has learned |

## Running it

The whole setup is one installer script, `run.sh`, for a Linux PC (Ubuntu or Debian; an AMD or NVIDIA GPU is
optional, for the learned predictor). It installs KiCad, Freerouting, the Python tools and Claude Code, writes this
repository, and adds the `pcb` command:

```
bash run.sh            # install, or --update to update an existing install
pcb start              # run the cycles in the background
pcb status             # what is happening now
pcb dash               # open the dashboard (a page on the PC; link with a private key)
pcb tell "..."         # a message to the Lead, read before its next plan
pcb stop               # stop after the current step
pcb github push        # update this GitHub copy now (it also happens on its own)
```

## Reading the history

The agents commit every step of every cycle, dozens of commits a day. So that the history reads well, GitHub gets it in
two forms:

- **`main`**: one commit per finished cycle, titled with what the cycle achieved and with a few plain bullet points
  (what was built, measured and decided, and what you did). Each commit holds the repository exactly as that cycle
  left it.
- **`full-history`**: every commit the agents made, as they made it. The Referee's reports and the ledger point at
  these commits.
- **Tags** mark each version that made its approach better (`router-v21`, `placer-v4`, ...), on the cycle that
  scored it.

---
This README, `docs/strategy-tree.svg` and `main`'s plain history are written by `pcb` from the dashboard's data each
time the PC updates GitHub.
