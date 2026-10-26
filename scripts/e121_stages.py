"""Build the stage map of the bus-vias version: two new stages in front of Router v40's stages."""
import json

s = json.load(open("runs/builder/e121/stages_v40.json"))
new = [
    dict(id="bus-vias", label="Place every sealed pad's in-pad via first", kind="plan",
         does="Before any track, place the in-pad via of every walled-in pad (exact geometry against the board and each other); they become obstacles for all other nets.",
         params=dict(PCB_E121=1, PCB_E119=1, designer_file="none")),
    dict(id="bus-lanes", label="Lay the bus tracks around the vias", kind="route",
         does="Our own bus router lays ribbon lanes and short connections (at most 25 percent of the budget); a failed lane drops alone; lanes that would wall in a connection are handed off.",
         params=dict(core_share=0.25, PCB_E091=1, PCB_E096=1, PCB_CORE_EXP_MULT=16)),
]
json.dump(new + s, open("runs/builder/e121/stages_new.json", "w"), indent=1)
print([x["id"] for x in new + s])
