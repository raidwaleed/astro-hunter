import glob,numpy as np
from astropy.io import fits
S=[]
for f in sorted(glob.glob('/tmp/claude-0/s/692694774942/scratchpad/xsh/d/*.fits')):
    h=fits.open(f); t=h[1].data; S.append((h[0].header['MJD-OBS'],t['WAVE'][0]*10,t['FLUX'][0],t['ERR'][0],h[0].header.get('SPEC_RES')))
def line(X,x,hw,cb):
    F=[];W=[];E=[]
    for m,w,f,e,_ in X:
        q=np.zeros(len(w),bool)
        for a,b in cb: q|=(w>a)&(w<b)
        c=np.polyval(np.polyfit(w[q],f[q],1),w); v=(w/x-1)*299792; l=abs(v)<hw; dw=np.median(np.diff(w[l]))
        F.append(((f-c)[l]).sum()*dw); E.append(np.std((f-c)[q])*np.sqrt(l.sum())*dw)
        y=np.convolve((f-c),np.ones(5)/5,'same'); pk=y[l].max(); a=v[l][y[l]>pk/2]; W.append(a.max()-a.min())
    return np.array(F),np.array(E),np.array(W)
U=[s for s in S if s[1][0]<4000]; V=[s for s in S if s[1][0]>4000]; print('n',len(U),len(V),'R',U[0][4],V[0][4])
hb=line(U,4861.3,1500,[(4790,4825),(4890,4905)]); he=line(U,4685.7,800,[(4640,4665),(4735,4770)]); hei=line(U,4471.5,1200,[(4405,4440),(4500,4560)]); ha=line(V,6562.8,1800,[(6450,6500),(6610,6655)])
for n,r in (('Hb',hb),('HeII',he),('HeI4471',hei),('Ha',ha)): print(n,'flux sum',f'{r[0].sum():.3e} +- {np.sqrt((r[1]**2).sum()):.1e}','ratio to Hb %.4f'%(r[0].sum()/hb[0].sum()),'FWHM each',np.round(r[2]).astype(int))
print('HeII/Hb per exposure',np.round(he[0]/hb[0],3)); print('widths Ha: median',np.median(ha[2]),'min',ha[2].min(),'max',ha[2].max(),' Hb median',np.median(hb[2]))
# Balmer jump
for s in U[:3]: 
    a=np.median(s[2][(s[1]>3560)&(s[1]<3630)]); b=np.median(s[2][(s[1]>4140)&(s[1]<4300)]); print('flux 3600/4200',round(a/b,2))
