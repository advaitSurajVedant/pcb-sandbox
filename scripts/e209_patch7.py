p = "router/core/ribbons.py"
s = open(p).read()
s = s.replace("    reach = ESC + 0.5 * (len(ends) - 1) * min(pitch, 1.0)   # clear of the pads and of the ribbon's own width",
              "    reach = ESC   # (tried: ESC + half the ribbon width with cells slid out to it: fewer wires legal, 15 of 87 against 26)")
s = s.replace('''        if leading and pr < reach and k < len(raw) - 1:   # a cell centre beside / behind the row: slide it out to the ribbon's side
            q = (q[0] + e_[0] * (reach - pr), q[1] + e_[1] * (reach - pr))
        else:
            leading = False''', '''        if leading and pr < reach + 0.2 and k < len(raw) - 1:   # a cell centre beside / behind the row: drop it
            continue
        leading = False''')
open(p, "w").write(s)
