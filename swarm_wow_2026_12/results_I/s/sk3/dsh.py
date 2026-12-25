import numpy as np
r=np.radians
def dsh(a,b):
    q1,e1,i1,w1,O1=a;q2,e2,i2,w2,O2=b;i1,w1,O1,i2,w2,O2=map(r,(i1,w1,O1,i2,w2,O2))
    I=2*np.arcsin(np.sqrt(np.sin((i2-i1)/2)**2+np.sin(i1)*np.sin(i2)*np.sin((O2-O1)/2)**2))
    s=-1 if abs((O2-O1+np.pi*0)%(2*np.pi))>np.pi else 1
    P=w2-w1+2*s*np.arcsin(np.clip(np.cos((i2+i1)/2)*np.sin((O2-O1)/2)/np.cos(I/2),-1,1))
    return np.sqrt((e2-e1)**2+(q2-q1)**2+(2*np.sin(I/2))**2+((e1+e2)/2*2*np.sin(P/2))**2)
D=(.811,.942,107.3,54.9,312.7);P=(.88,.87,111.03,44.56,308.59)
print('D-P128',dsh(D,P),'D-ESC',dsh(D,(.654,.979,107.8,74.2,294.7)),'D-FOR',dsh(D,(1.005,.903,108.1,7.1,297.3)),'D-IFR',dsh(D,(.997,.954,107.1,15.7,308.4)),'P128-IFR',dsh(P,(.997,.954,107.1,15.7,308.4)),'D-M2025P1',dsh(D,(.9,.95,125,45.8,305.6)))
B=(.951,.940,90.8,154.4,198.0);O=(.979,.95,100.8,164.1,202.4);print('B-OCU',dsh(B,O),'B-S1',dsh(B,(.936,.91,99.4,148.9,165.4)))
A=(.942,.963,69.9,206.1,339.0);J=(.944,.94,92.9,206.1,343.5);print('A-J',dsh(A,J))
