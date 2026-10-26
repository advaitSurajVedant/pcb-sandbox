p="router/e138_launch.py"
s=open(p).read()
s=s.replace('"karabas": "pcbench__karabas-nano_karabas-nano-revB"}','"karabas": "pcbench__karabas-nano_karabas-nano-revB",\n          "120ch": "pcbench__kitspace_120-channel-test-board"}')
s=s.replace('ARM = sys.argv[2] if len(sys.argv) > 2 else "A"\n','ARMS = (sys.argv[2] if len(sys.argv) > 2 else "A").split(",")   # e.g. T,U: one job, both arms\n')
a=s.index("res = {}")
body=s[a:]
head=s[:a]
body=body.replace("res = {}\nfor short, bid in BOARDS.items():","res = {}\nfor ARM, (short, bid) in [(a_, kv) for a_ in ARMS for kv in BOARDS.items()]:",1)
open(p,"w").write(head+body)
