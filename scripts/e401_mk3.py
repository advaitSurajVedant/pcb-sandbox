s = open("scripts/e401_sort.py").read()
s = s.replace("runs/builder/e401/s2.json", "runs/builder/e401/s3.json")
s = s.replace('if "newOUT" in kinds:',
              'if any(x.startswith("kept") and x.endswith("*") for x in kinds) and "new" in kinds:\n'
              '                    c = "S"\n                elif "newOUT" in kinds:', 1)
open("scripts/e401_sort3.py", "w").write(s)
