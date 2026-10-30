import json
import sys
for a in "MRN":
    i = json.load(open("%s/aleste-%s-989/info.json" % (sys.argv[1], a)))
    print(a, "sites", i.get("sites"), "conn", i.get("scope_connections"), "nets", i.get("scope_nets"),
          "dsn", i.get("scope_dsn"), "ripped", i.get("ripped_items"), "t", i.get("s"))
