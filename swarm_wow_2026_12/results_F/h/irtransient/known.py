import pandas as pd,numpy as np,re
rows=[]
w=pd.read_csv('papers/wang26.csv'); rows+=[(a,float(b),float(c)) for a,b,c in w.iloc[:,:3].values]
t=open('papers/2401.01403.html',errors='replace').read()
for r in re.findall(r'<tr.*?</tr>',t,re.S):
    x=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',r)); m=re.search(r'(WTP \w+).*? (\d+\.\d+) (-?\d+\.\d+) 0\.\d',x)
    if m: rows.append(('M24_'+m[1],float(m[2]),float(m[3])))
g=pd.read_csv('alerts.csv',skipinitialspace=True); g.columns=[c.strip('# ') for c in g.columns]
rows+=[('G_'+str(a),b,c) for a,b,c in g[['Name','RaDeg','DecDeg']].values]
K=pd.DataFrame(rows,columns=['n','ra','dec'])
def near(ra,de,r=5):
    s=np.hypot((K.ra-ra+180)%360*0+((K.ra-ra+180)%360-180)*np.cos(np.radians(de)),K.dec-de)*3600
    return ';'.join(K.n[s<r])
