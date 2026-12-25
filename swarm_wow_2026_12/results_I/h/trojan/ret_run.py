from cls_ret import *
import sys
tb,tf,tag,sh=sys.argv[1:5]
o=scan(tb,tf,shift=float(sh)); o.to_csv(f'ret_{tag}.csv',index=False)
f=o[o.tot>=20]; print(tag,'rows',len(o),'objs',o.name.nunique(),'tot>=20kyr:',len(f),f.name.nunique(),'>=50:',(o.tot>=50).sum(),'>=99',(o.tot>=99).sum())
if float(sh)==0: print(f.sort_values('tot',ascending=False).to_string())
