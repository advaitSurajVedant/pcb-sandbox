"""E385 s5: export DSN of a routed board with nothing lifted (variants), run FR briefly, read start unrouted count.
usage: e385_s5.py <short> <variant>   variants: raw (plain export-dsn), patched (make_dsn text patches), quote (+quote rename)"""
import re, subprocess, sys, json
from pathlib import Path
sys.path.insert(0, "scripts")
import section_route3 as M
from eval import kicad_py, sexpr
from eval.baselines import freerouting as base

short, var = sys.argv[1], sys.argv[2]
name = M.BOARDS[short]
rd = M.SUITE / name / "s0"
routed, inp = rd / "routed.kicad_pcb", rd / "input.kicad_pcb"
w = Path("/home/advait/pcb-sandbox/runs/builder/e385/s5work") / short / var
w.mkdir(parents=True, exist_ok=True)
dsn = w / "r.dsn"
kicad_py.run("export-dsn", routed, dsn)
text = dsn.read_text()
if var != "raw":
    tree = sexpr.parse_file(inp)
    minima = M.keepout.board_minima(inp.with_suffix(".kicad_pro"))
    text, _ = M.keepout.strip_permissive_keepouts(text, M.keepout.permissive_zone_polygons(tree))
    text, _ = M.keepout.power_layers_to_signal(text)
    text = M.keepout.clamp_dsn(M.keepout.patch_dsn(text, M.keepout.netless_items(tree)), minima)
    text = M.keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
    text = M.rules.apply_board_rules(text, tree, minima)[0]
    if var in ("quote", "zone"):
        text = re.sub(r'"([^"\n()]*/)"(\w+)""', r'"\1_\2_"', text)
    if var == "zone":
        import pcbnew
        zb = pcbnew.LoadBoard(str(routed))
        zn = {z.GetNetname() for z in zb.Zones() if not z.GetIsRuleArea()}
        zn = {re.sub(r'"([^"\n()]*/)"(\w+)""', r'"\1_\2_"', x) for x in zn}
        text = M.single_pin(text, {x.strip('"') for x in re.findall(r'\(net ("[^"]*"|\S+)', text[text.index("(network"):])} - zn)
        print("zone nets", len(zn))
dsn.write_text(text)
cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(w / "r.ses"), "-mt", "1",
       "--router.job_timeout=00:00:15", "--router.fanout.enabled=false"]
with open(w / "fr.log", "w") as lf:
    try:
        subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=90, cwd=w)
    except subprocess.TimeoutExpired:
        pass
t = (w / "fr.log").read_text()
m = re.search(r"for (\d+) unrouted", t)
wn = re.search(r"loaded with (\d+) warning", t)
op = len(M.F.opens(M.F.drc(routed)) or [])
print(json.dumps({"board": short, "var": var, "fr_start": m and int(m.group(1)), "dsn_warn": wn and int(wn.group(1)), "kicad_opens": op}))
