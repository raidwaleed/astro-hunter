import sys,io,contextlib,numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/test.py').read().split("P=pul(f,fd); c0=")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
v,*_=fit(none,keep,ss); a=pd.read_csv(D+'phot.csv').sort_values('t'); a=a[(abs(a.t-61269.265)<12)&(a.see<4)]
print('date        filter  magnitude above(+)/below(-) the usual level at that point of the orbit; usual spread %.2f'%j)
from astropy.time import Time
rows=[]
for t,b,m in a[['t','flt','mag']].values: k='gri'.index(b); u=v[k]+orb(np.array([t-T0]),b,0)[0]; rows.append((t-61269.265,u-m,b)); print(Time(t,format='mjd').iso[:16],b,'%.2f  %+.2f'%(m,u-m),'  orbit phase %.2f'%(((t-T0)/Po)%1))

pd.DataFrame(rows,columns=['d','ex','b']).to_csv(D+'burst.csv',index=False)
