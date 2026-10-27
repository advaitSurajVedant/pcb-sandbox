import re
p="scripts/e167_data.py"; s=open(p).read()
s=s.replace("def run_router(name):","def run_router(name, cap=None):")
s=s.replace("    b = int(budget.for_input(w / \"input.kicad_pcb\")[\"route_s\"])\n","    full = int(budget.for_input(w / \"input.kicad_pcb\")[\"route_s\"])\n    b = min(full, cap) if cap else full\n")
s=s.replace("    return b, r.returncode, time.time() - t0","    return b, r.returncode, time.time() - t0, full")
s=s.replace("""        b, rc, s = run_router(sys.argv[2])
        print(json.dumps(make_rows(sys.argv[2], {"budget_s": b, "exit": rc, "route_s": round(s)})))""","""        cap = int(sys.argv[3]) if len(sys.argv) > 3 else None
        b, rc, s, full = run_router(sys.argv[2], cap)
        print(json.dumps(make_rows(sys.argv[2], {"budget_s": full, "cap_s": cap, "used_budget_s": b, "exit": rc, "route_s": round(s)})))""")
open(p,"w").write(s)
