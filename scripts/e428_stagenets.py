import subprocess,sys
W="/home/advait/pcb-sandbox/runs/builder/e428/s2/work/kitspace_120-channel-test-board-on/"
for f in ["01-import","03-reroute","06-fallback","07-fr-ripup","11-last_pass"]:
    print(f); print(subprocess.run(["python3","/home/advait/pcb-sandbox/scripts/e428_netinfo.py",W+"stages/"+f+".kicad_pcb","Net-(C3-Pad1)","Net-(C4-Pad1)"],capture_output=True,text=True).stdout)
s=open(W+"fr-work/stage1.ses").read()
print("ses wires",s.count("(wire"),"vias",s.count("(via "))
