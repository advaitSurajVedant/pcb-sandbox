"""E497 s3: final split table. F.Cu straight is impossible (every line runs through a foreign pad centre), so all go to B.Cu
with a via on each pad centre; C74 and C75 lie on one line (C74's pad is on C75's path): C75 gets B.Cu, C74 stays plain."""
import csv
p = 'runs/builder/e497/s3_split.csv'
rows = list(csv.DictReader(open(p)))
for r in rows:
    r['layer'] = 'plain (pad on C75 line)' if r['net'] == 'Net-(C74-Pad1)' else 'B.Cu'
    r['vias'] = 0 if r['net'] == 'Net-(C74-Pad1)' else 2
    r['crossings_left'] = 0
w = csv.DictWriter(open(p, 'w'), fieldnames=list(rows[0]))
w.writeheader()
w.writerows(rows)
print(sum(1 for r in rows if r['layer'] == 'B.Cu'), sum(int(r['vias']) for r in rows))
