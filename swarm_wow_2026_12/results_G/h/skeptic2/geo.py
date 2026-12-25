import numpy as np
# eclipse geometry with MC: total duration (1st-4th) ~, depth -> k, a from masses, sdB radius
G=2942.2 # Rsun^3/(Msun d^2)
rng=np.random.default_rng(0)
# WD M-R (zero T, Eggleton) x1.05-1.3 inflated
def Rwd(m): return .0114*np.sqrt((m/1.44)**(-2/3)-(m/1.44)**(2/3))*(1+3.5*(m/.00057)**(-2/3)+.00057/m)**(-2/3)
for n,P,d,sd,t14,ell,beam,plx,eg,Gm,AG,BR in(('B',.2700685,.0205,.0007,13.0,.93,.59,1.627,.013,13.963,None,-.174),('C',.2608474,.0100,.0006,14.0,1.47,.62,.991,.011,14.457,None,-.315),('D',.2490753,.0160,.0006,14.0,1.48,.86,1.702,.01,13.693,None,-.245)):
    k=np.sqrt(d); print('==',n,'k=Rwd/Rsd %.3f'%k)
    # Rsd from photometry for Teff 25-32kK: BC_G; intrinsic BP-RP ~ -0.42(25k) -0.48(30k)
    for T,br0,BC in((25000,-.40,-2.45),(28000,-.44,-2.75),(32000,-.48,-3.05)):
        E=max(0,BR-br0); A=2.0*E; Mg=Gm-5*np.log10(100/plx)-A; L=10**(-.4*(Mg+BC-4.74)); R=np.sqrt(L)*(5772/T)**2; g=np.log10(.47/R**2)+4.438
        out=[]
        for m1 in(.35,.47):
          for m2 in(.3,.45,.6,.8):
            a=(G*(m1+m2)*P**2)**(1/3)*(4*np.pi**2)**0*(1/ (1))
            a=((G*(m1+m2))*P**2/(4*np.pi**2))**(1/3) if G>5000 else (2942.2*(m1+m2)*P**2/(4*np.pi**2)*1.0)**(1/3)
            pass
        a=lambda M:4.2083*(M*P**2)**(1/3)  # Rsun, P in d
        w=k*R
        # b from t14
        rr=[]
        for m1,m2 in((.47,.4),(.47,.6),(.35,.35),(.47,.8)):
            aa=a(m1+m2); ch=np.sin(np.pi*t14/1440/P)*aa/(R+w); 
            tmax=P*1440/np.pi*np.arcsin((R+w)/aa); K1=212.9*m2/(m1+m2)**(2/3)/P**(1/3); el=.5*0+1.5*(m2/m1)*(R/aa)**3*1e3*1.0
            rr.append((m1,m2,'tmax %.0f min'%tmax,'b/(R1+R2) %.2f'%np.sqrt(max(0,1-ch**2)),'K1 %.0f'%K1,'ell~%.1f ppt'%el,'Rwd cold %.4f'%Rwd(m2)))
        print(T,'AG %.2f R1 %.3f logg(.47) %.2f R2 %.4f'%(A,R,g,w)); [print('    ',q) for q in rr]
    print(' beaming K ~',round(beam*1e-3*299792/1.35),'km/s if factor 1.35')
