"""E103: print the padvia / offlayer / overlaps lines of the dry core logs, short."""
import re
R = "runs/builder/"
for b in ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]:
    print(b)
    for tag, p in (("e103", R + f"e103/{b}/wonv/core.log"), ("e100", R + f"e100/{b}/won/core.log")):
        t = open(p).read()
        for pat in (r"E103 padvia:.*", r"E100 offlayer:.*", r'"overlaps": \d+', r'"left_reasons": \{[^}]*\}', r'"dropped_stub": \d+'):
            for m in re.findall(pat, t)[:1]:
                print("  ", tag, m[:300])
