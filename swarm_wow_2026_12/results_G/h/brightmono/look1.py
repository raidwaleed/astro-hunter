import pandas as pd,sys
pd.set_option('display.width',280)

def gates(e):
    r=e.sap/e.dep; st=e[['stepL','stepR']]
    g={}
    g['score']=e.score>=7.5
    g['sap']=r.between(.6,1.5)
    g['steps']=(e.stepL>.55*e.dep)&(e.stepR>.55*e.dep)&(abs(e.stepL-e.stepR)<.7*e.dep)
    g['bkg']=(e.bkg.abs()*1e6<.5*e.dep)|(e.bkg_s.abs()<4)
    g['cen']=(e.mx_s.abs()<5)&(e.my_s.abs()<5)
    g['jit']=(e.px_s.abs()<5)&(e.py_s.abs()<5)
    g['dump']=True
    g['edge']=e.edge>.15
    g['single']=e.nsim<=2
    g['co']=e.cofrac<.12
    g['deep']=e.dep<30000
    return pd.DataFrame(g,index=e.index)
if __name__=='__main__':
    e=pd.read_csv(sys.argv[1]+'_events.csv')
    G=gates(e); m=pd.Series(True,index=e.index)
    print('all',(e.sign>0).sum(),(e.sign<0).sum())
    for c in G: m&=G[c]; print(c,(m&(e.sign>0)).sum(),(m&(e.sign<0)).sum())
    k=e[m].sort_values('score',ascending=False); k.to_csv(sys.argv[1]+'_pass.csv',index=False)
    print(k[['tic','sector','cam','tmag','rms6','sign','score','t0','dur','dep','sap','stepL','stepR','bkg_s','mx_s','my_s','px_s','py_s','dumpin','dumpeg','edge','nsim','cofrac']].round(2).to_string())
