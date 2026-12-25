import re
s=open('ecl.py').read()
s=s.replace("    F=np.nanmean(fl[o2],0)","    nra,nde=NB[tic];nx,ny=w.all_world2pix(nra,nde,0);G=np.exp(-((X-nx)**2+(Y-ny)**2)/2/.75**2);aa=(W2*D*G).sum()/(W2*G*G).sum();qn=aa*aa*(W2*G*G).sum()")
s=s.replace("dchi2_target=bb[0]-q0","dchi2_target=bb[0]-q0,dchi2_neighbour=bb[0]-qn").replace("np.linspace(P*.9965,P*1.0035,141)","np.linspace(P*.9998,P*1.0002,5)")
from tools_nb import NB
exec(s.replace("if __name__=='__main__':","NB=NB\nif True:"))
