import sys
sys.argv = ["x", "Aleste", "100000"]
src = open("scripts/e385_bisect.py").read().split("res = []")[0]
exec(src)
print("empty", start_count([]))
print("good all", start_count(good))
