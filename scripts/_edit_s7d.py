p="router/bundle_core/draw.py"
s=open(p).read()
s=s.replace("r = _probe(ck, ix, dc, via, half=True) if dc else None","r = _probe(ck, ix, dc, via, half=True) if (dc and not os.environ.get(\"BC_NOREMAKE\")) else None")
s=s.replace("import math\nimport time","import math\nimport os\nimport time",1)
open(p,"w").write(s)
