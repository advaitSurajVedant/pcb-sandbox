---
name: plan-chain-loops-back-run-designer-through-gate
description: When a fix chain's named failing part returns to an earlier one (E472 s2 "fans" = E467), run the designer's copper through our own gate before a new shape
metadata:
  type: feedback
---
When a stopped version names the same failing part an earlier experiment named (E472 s2: 119 of 144 clashes lane-vs-fan at U1/U2 = E467's "whole-bundle fan"), the chain (E465-E472) has looped. Don't shape another construction; open a 1-step diagnose that runs the designer's own copper through the exact gate code, plus measures the designer's shape on the failing part (E473: stub, fan depth, layer).
**Why:** the gate had never seen the designer's copper; if the designer fails it, every lay was judged by a broken test (one mask/gate pad-model mismatch was already found in E472 s2).
**How to apply:** branch in the bead: designer passes -> copy its measured shape; designer fails -> fix the gate column first. Related: [[plan-two-dryfit-fails-run-skipped-control]].
