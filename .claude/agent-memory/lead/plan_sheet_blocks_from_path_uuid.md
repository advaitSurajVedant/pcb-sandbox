---
name: plan-sheet-blocks-from-path-uuid
description: Schematic sheet of a footprint = first uuid of its (path ...); Sheetname/Sheetfile empty on Aleste; fd missing, for-loops refused in Bash
metadata:
  type: project
---
Blocks by schematic sheet (D016, E427, 11-07): the Sheetfile/Sheetname properties are empty on Aleste (KiCad 9 board),
but each footprint's `(path "/<sheet-uuid>/<part-uuid>")` gives the sheet: Aleste has 6 sub-sheets (91/66/49/26/22/20
parts) and 39 root parts; PSLab has 1 sheet, so it needs area clusters.

**Why:** a block plan by sheet looked impossible from the properties alone.
**How to apply:** `rg -o '\(path "/[0-9a-f-]+/' <board> | sort | uniq -c`. Board files: `rg --files data/boards -g
'*.kicad_pcb'` (fd is not installed; Bash `for` loops are refused by the sandbox check).
