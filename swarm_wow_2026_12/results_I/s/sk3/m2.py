import re,math,sys
L={'D':(132.8,32.7,-28.0,56.2,245.9,-38.5),'A':(338.9,240.3,45.9,42.5,239.2,63.9),'B':(198.1,156.9,67.2,51.5,287.0,51.8),'C':(178.1,157.2,66.5,47.7,307.9,51.2),'J':(343.5,246.5,29.7,52.6,253.5,50.5)}
r=math.radians
def sep(a,b,c,d): return math.degrees(math.acos(min(1,math.sin(r(b))*math.sin(r(d))+math.cos(r(b))*math.cos(r(d))*math.cos(r(a-c)))))
fl=lambda s:float(s) if s.strip() else float('nan')
for f in ['streamfulldata2026','streampending2026','streamremovedfinally2026']:
  rows=[]
  for l in open('mdc/'+f+'.txt',encoding='latin1'):
    if l[:1]!='"':continue
    c=[x.strip() for x in l.strip().strip('"').split('"|"')]
    try: rows.append((c,fl(c[10]),fl(c[11]),fl(c[12]),fl(c[15]),fl(c[17]),fl(c[18])))
    except Exception as e: pass
  print(f,len(rows))
  for k,(s,ra,de,v,sl,be) in L.items():
    out=[]
    for c,S,R,D,V,SL,B in rows:
      ds=(S-s+180)%360-180
      if math.isnan(SL) or math.isnan(B): 
        if math.isnan(R) or math.isnan(D): continue
        eps=r(23.4393);sb=math.sin(r(D))*math.cos(eps)-math.cos(r(D))*math.sin(eps)*math.sin(r(R));B=math.degrees(math.asin(sb));SL=math.degrees(math.atan2(math.sin(r(R))*math.cos(eps)+math.tan(r(D))*math.sin(eps),math.cos(r(R))))-S
      d=sep(SL,B,sl,be)
      if d<10 and abs(ds)<15 and not abs(V-v)<=8: out.append((d+abs(ds)/4+abs(0 if V!=V else V-v),round(d,1),round(ds,1),V,round(R,1),round(D,1),c[1],c[2],c[3],c[4],c[6][:45],c[7],'N',c[25] if len(c)>25 else '',c[30][:90] if len(c)>30 else '',c[33][:60] if len(c)>33 else ''))
    print(k)
    for o in sorted(out,key=lambda x:x[0])[:9]: print('  ',o[1:])
