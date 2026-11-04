"""E346 step 3: make scripts/e346_split_dbg.py = e346_split.py + a per-net log of how many bundle pin pairs of each multi-pin net the lay matched.
Run: python3 scripts/e346_otherpair_patch.py; E346_ARM=P2 E346_OPDBG=1 python3 scripts/e346_split_dbg.py -> runs/builder/e346/otherpair_P2.jsonl"""
s = open('scripts/e346_split.py').read()
a = "                                laid = (pa, pb)\n"
assert a in s
s = s.replace(a, a + "                                matched.add((pa, pb))\n", 1)
a = "                laid = None\n                for (pa, pb) in ps:"
assert a in s
s = s.replace(a, "                laid = None\n                matched = set()\n                for (pa, pb) in ps:", 1)
a = "                for k_, v_ in cat.items():\n                    sf[k_] += df * v_ / tm\n"
assert a in s
add = '''                if os.environ.get("E346_OPDBG"):
                    ex_ = set().union(*[st for q, st in zip(ps, sets) if st and q in matched and q != laid]) - lset if matched else set()
                    with open(OUT / "otherpair_P2.jsonl", "a") as fo_:
                        fo_.write(json.dumps(dict(board=n, net=m_, npairs=len(ps), laid_pairs=len(matched), other_pair_mm=df * cat["other_pair"] / tm,
                                                  other_laid_mm=df * sum(s[3] for s in sm if s[4] in ex_) / tm)) + "\\n")
'''
s = s.replace(a, a + add, 1)
open('scripts/e346_split_dbg.py', 'w').write(s)
