import sys; from classify import *
XF,d=load('proF');XB,_=load('proB'); X=np.concatenate([XB[::-1],XF[1:]]); n=2000
c,M=bary(X); a,e,i,O,w,Ma=elems(X,c[:,None],M); L=O+w+Ma
for s,t,h,st in (('2022 OU15','N',400,20),('2014 JB80','U',120,6),('2014 QA43','S',60,2),('2019 RJ2','S',60,2),('P/2015 B1','S',60,2),('2025 NE203','N',200,20)):
    j=5+int(np.where(d.full_name.str.contains(s,regex=False))[0][0]); p=np.degrees(L[:,j]-L[:,PL[t]]); p=(p+180)%360-180
    print(s,t,f'every {st*50} yr, from {-h*50} yr:',p[n-h:n+h+1:st].round().astype(int))
