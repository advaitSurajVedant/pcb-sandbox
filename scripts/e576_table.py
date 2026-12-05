import json,glob
rows=[json.load(open(f)) for f in sorted(glob.glob('runs/e576/rows/*.json'))]
json.dump(rows,open('runs/e576/step1.json','w'),indent=1)
L=["| board | lone nets | lone vias | found | kept | removed | % | blocked (found-no) | gate |","|---|---|---|---|---|---|---|---|---|"]
tv=tr=0;ok=0
for r in rows:
    if r.get('error') or not r.get('lone_vias'): L.append("| %s | %s | 0 | | | | | %s | |"%(r['board'][8:],r.get('lone_nets'),r.get('error','')));continue
    tv+=r['lone_vias'];tr+=r['vias_removed']
    ok+= r['pct_removed']>=25 if 'pct_removed' in r else 0
    L.append("| %s | %d | %d | %s | %s | %s | %s | %s | %s |"%(r['board'][8:],r['lone_nets'],r['lone_vias'],r.get('laid_found'),r.get('kept'),r.get('vias_removed'),r.get('pct_removed'),r.get('blocked'),r.get('clean_gate')))
print("\n".join(L));print(tv,tr,round(100*tr/max(tv,1),1),"boards>=25%:",ok)
open('runs/e576/table.md','w').write("\n".join(L))
