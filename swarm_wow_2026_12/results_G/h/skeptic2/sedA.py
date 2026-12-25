import numpy as np
# extinction-corrected luminosity, two extinction choices; alpha-Teff 4500-4700
d={ 'plx1.262':1000/1.262,'plx1.326':1000/1.3255}
K=8.647;J=9.531;H=8.811;G=11.8038;W1=8.513;W2=8.587
# colour: Teff 4600 giant intrinsic (J-K)=.67 (+-.03), G-K~2.27(+-.08) (Gonzalez Hernandez-type scale), BP-RP ~1.20
for nm,obs,it,co in(('J-K',J-K,.67,.243*3.1*.69/.69*.0+0.163),('BP-RP',1.8108,1.20,.41),('G-K',G-K,2.28,.79-.112)):
    print(nm,'E=',round(obs-it,3),'A_V=',round((obs-it)/co,2))
for av in(1.2,1.5,1.8):
  for n,D in d.items():
    MK=K-5*np.log10(D/10)-.112*av
    for T in(4600,):
        BCK=2.28 # Mbol=MK+BCK at 4600 K
        Mb=MK+BCK; L=10**(-.4*(Mb-4.74)); R=np.sqrt(L)*(5772/T)**2
        print('AV',av,n,'MK %.2f L %.1f R %.2f'%(MK,L,R),'M(logg)=',{g:round(10**(g-4.438)*R*R,2) for g in(2.7,2.8,2.9,3.0,3.1)}, 'MG0 %.2f'%(G-5*np.log10(D/10)-.77*av))
# companion light: M_G and M_K of dwarfs (Pecaut & Mamajek 2013): mass:(MG,MK,Teff)
D={.7:(7.1,4.65),.75:(6.65,4.4),.8:(6.15,4.15),.85:(5.75,3.95),.9:(5.35,3.75),.95:(5.0,3.55),1.0:(4.68,3.33),1.3:(3.35,2.4),1.4:(3.0,2.15),1.6:(2.4,1.8),1.9:(1.8,1.45)}
MGg,MKg=1.05,-1.0
import sys
MGg=G-5*np.log10(1000/1.3255/10)-.77*1.5; MKg=K-5*np.log10(1000/1.3255/10)-.112*1.5; print('giant MG',MGg,'MK',MKg)
for m,(g,k) in D.items():
    for n in(1,2):
        if n==2 and m>1.0 or n==1 and m<1: continue
        fr=n*10**(-.4*(g-MGg)); fk=n*10**(-.4*(k-MKg)); F=fr/(1+fr); M1,M2=1.3,n*m; al=1-F*(M1+M2)/M2
        print(f'{n}x{m}: G light {100*F:.1f}% K light {100*fk/(1+fk):.1f}% photocentre ratio {al:.3f}')
