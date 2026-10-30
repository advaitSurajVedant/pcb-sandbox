p = "router/core/spine.py"
s = open(p).read()
s = s.replace('''        if pts is None:
            return None, "leg %d blocked" % i''', '''        if pts is None:
            if os.environ.get("E241_DBG"):
                gi, gj = int(round((slots[i][0] - x0) / RES)), int(round((slots[i][1] - y0) / RES))
                si, sj = int(round((es[i][0] - x0) / RES)), int(round((es[i][1] - y0) / RES))
                print("  leg", i, "layer", li, "Le", Le, "pin", [round(v, 2) for v in es[i]], "slot", [round(v, 2) for v in slots[i]],
                      "Dpin %.2f Dslot %.2f" % (Dw[li][si, sj], Dw[li][gi, gj]), flush=True)
            return None, "leg %d blocked" % i''')
s = s.replace("import heapq\n", "import heapq\nimport os\n", 1)
open(p, "w").write(s)
