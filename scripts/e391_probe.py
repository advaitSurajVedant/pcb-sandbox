import sys,json
sys.path.insert(0,'scripts')
import section_route3 as R3
from router.bundle_finish import finish as F
d=F.drc(sys.argv[1])
for n,a,b in F.opens(d): print(n,a.get('description','')[:70],'|',b.get('description','')[:70])
