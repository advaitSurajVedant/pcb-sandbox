import sys
short0 = sys.argv[1]
sys.argv = ["x", short0, "30"]
exec(open("scripts/e385_subset.py").read().split('if __name__')[0])
print(short0, "before (quote DSN as is):", start_count([]), flush=True)
