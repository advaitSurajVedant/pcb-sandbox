p="router/bundle_core/draw.py"
s=open(p).read()
s=s.replace("(dc and not os.environ.get(\"BC_NOREMAKE\"))","dc")
s=s.replace("import math\nimport os\nimport time","import math\nimport time",1)
open(p,"w").write(s)
