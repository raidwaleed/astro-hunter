# how often does an unrelated clock give as strong a pulse as the slowdown clock, in the new images?
import io,contextlib,numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/final.py').read().split("print('scale 1 = average")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
def sc(f_,g): v,V,c,_=fit((co[nC:]@basis(tt,g,f_,fd))[None,:],keep,ss); return v[-1],np.sqrt(V[-1,-1])
s0,e0=sc(f,0.); rng=np.random.default_rng(11); L=np.array([sc(f+rng.choice([-1,1])*rng.uniform(.8,40),rng.uniform())[0] for _ in range(1500)])
print('N',keep.sum(),'slowdown clock %.3f +- %.3f; unrelated clocks: mean %.3f scatter %.3f; at least as strong: %.4f'%(s0,e0,L.mean(),L.std(),(L>=s0).mean()))
