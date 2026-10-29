f='router/core/ribbons.py'
s=open(f).read()
old='''        for lay_try in dict.fromkeys([lay0, "F.Cu" if lay0 == "B.Cu" else "B.Cu"]):'''
new='''        pl = [pad_layer(p_) for p_ in pa + pb if pad_layer(p_)]
        pref = max(set(pl), key=pl.count) if pl else lay0
        for lay_try in dict.fromkeys([pref, lay0, "F.Cu" if lay0 == "B.Cu" else "B.Cu"]):'''
assert old in s
open(f,'w').write(s.replace(old,new,1))
