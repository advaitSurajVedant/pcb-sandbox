#!/bin/bash
cd "$TMPDIR/fr"
for c in app/freerouting/io/specctra/parser/*.class; do
  n=$(echo "$c" | sed 's#/#.#g;s#\.class$##')
  if javap -p -c -cp . "$n" 2>/dev/null | grep -qE "NetClass.useLayer|setActiveRoutingLayer"; then echo "$n"; fi
done
javap -p -cp . app.freerouting.rules.NetClass | grep -i active
