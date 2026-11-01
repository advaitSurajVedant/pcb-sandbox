src = open("scripts/e295_split.py").read().split("stages = [")[0]
exec(src)
S8 = load(R / "stages" / "08-fr-ripup.kicad_pcb")
ln = lanes[0]
it = S8[ln["net"]]
for x in it:
    print(x)
print(ln["pts"], ln["near"], ln["far"])
