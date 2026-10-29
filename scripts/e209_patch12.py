f='router/core/ribbons.py'
s=open(f).read()
old='''            return "wire"
    return ""'''
new='''            bb = osh.BBox()
            return "wire@%.1f,%.1f" % (bb.GetCenter().x / MM, bb.GetCenter().y / MM)
    return ""'''
assert old in s
s=s.replace(old,new)
s=s.replace('why=wn.split(" ")[0]','why=wn.split(" ")[0].split("@")[0]')
open(f,'w').write(s)
