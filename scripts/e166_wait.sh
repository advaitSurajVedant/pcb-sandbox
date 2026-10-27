#!/bin/bash
cd runs/builder/e166
for i in $(seq 1 55); do
  n=$(ls */res.json 2>/dev/null | wc -l)
  [ "$n" -ge 6 ] && break
  sleep 10
done
echo res.json files: $n
cat */res.json 2>/dev/null
