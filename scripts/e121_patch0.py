p = "router/e121_launch.py"
s = open(p).read()
s = s.replace('''           PCB_CORE_EXP_MULT="16",
           PCB_E119_DES=os.path.join(ROOT, "runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb"))
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
''', '''           PCB_CORE_EXP_MULT="16")
env.pop("PCB_E119_DES", None)
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
if mode.endswith("-hint"):  # oracle mode (designer's via spots): not a legal result
    env["PCB_E119_DES"] = os.path.join(ROOT, "runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb")
    mode = mode[:-5]
''')
s = s.replace("usage: e121_launch.py dry|run", "usage: e121_launch.py dry|run|run-hint")
open(p, "w").write(s)
p = "scripts/e121_bus.py"
s = open(p).read()
s = s.replace('PCB_E121="1", PCB_E119_DES=str(des), PCB_E119_LOG=str(lg))', 'PCB_E121="1", PCB_E119_LOG=str(lg))\nenv.pop("PCB_E119_DES", None)')
s = s.replace('runs/builder/e121/bus.json', 'runs/builder/e121/bus_nohint.json').replace('"runs/builder/e121/bus"', '"runs/builder/e121/bus_nohint"')
open(p, "w").write(s)
