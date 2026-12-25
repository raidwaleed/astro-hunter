import numpy as np,sys
z=np.load(f'cap_{sys.argv[1]}.npz');n=int(z['done']);E=z['E'][:n];T=z['T'][:n];lab=z['lab']
q,e,i,O,w=np.moveaxis(E,2,0)
h=np.stack([np.sin(i)*np.sin(O),-np.sin(i)*np.cos(O),np.cos(i)],-1);P=np.stack([np.cos(O)*np.cos(w)-np.sin(O)*np.sin(w)*np.cos(i),np.sin(O)*np.cos(w)+np.cos(O)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)],-1)
def D(A,B):
    a=np.where(lab==A)[0];b=np.where(lab==B)[0]
    return np.sqrt((q[:,a][:,:,None]-q[:,b][:,None])**2+(e[:,a][:,:,None]-e[:,b][:,None])**2+np.maximum(2-2*np.einsum('tac,tbc->tab',h[:,a],h[:,b]),0)+((e[:,a][:,:,None]+e[:,b][:,None])/2)**2*np.maximum(2-2*np.einsum('tac,tbc->tab',P[:,a],P[:,b]),0))
print('last t',T[-1])
for A,B in [('2024 OC2','2015 DA54'),('2024 OC2~a','2015 DA54'),('2024 OC2','169P'),('2015 DA54','169P'),('2024 OC2','2003 T12'),('2003 T12','169P'),('2024 OC2','2020 BX14'),('2020 BX14','169P'),('2015 DA54','2020 BX14')]:
    if A not in lab or B not in lab: continue
    d=D(A,B);m=d.reshape(n,-1);bt=T[m.argmin(0)];mm=m.min(0)
    print(A,'|',B,'min D med %.4f [%.4f %.4f]'%(np.median(mm),*np.percentile(mm,[5,95])),'t_min med %d [%d %d]'%(np.median(bt),*np.percentile(bt,[16,84])),'frac pairs min<.02 %.2f <.05 %.2f'%((mm<.02).mean(),(mm<.05).mean()))
    s=slice(0,n,max(1,n//14));print('   t',T[s].astype(int).tolist());print('   medD',np.median(m,1)[s].round(3).tolist())
