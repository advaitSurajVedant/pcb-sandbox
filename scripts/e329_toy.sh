#!/bin/bash
# E329 toy: net Y has pad-to-pad wire on both layers (blocks X). type normal | shove_fix | fix
cd /home/advait/pcb-sandbox; D=runs/builder/e329/toy; mkdir -p $D
for ty in normal shove_fix fix; do
  tys=""; [ $ty != normal ] && tys="(type $ty)"
  sed "s|(wiring )|(wiring (wire (path F.Cu 200 2000 -10000 18000 -10000)(net Y)$tys) (wire (path B.Cu 200 2000 -10000 18000 -10000)(net Y)$tys))|" runs/builder/e295/toy/v4.dsn > $D/$ty.dsn
  timeout 120 tools/freerouting -de $D/$ty.dsn -do $D/$ty.ses -mp 10 > $D/$ty.log 2>&1
  echo "$ty rc=$? ses=$(ls $D/$ty.ses 2>/dev/null)"
done
