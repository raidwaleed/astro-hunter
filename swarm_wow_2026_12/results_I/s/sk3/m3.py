import re,math,sys
L={'P128':(128.6,34.45,-27.0,57.0,252.4,-37.9),'JN':(335.5,0,0,52.6,261.5,50)}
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
      if d<12 and abs(ds)<30 and not abs(V-v)>8: out.append((d+abs(ds)/4+abs(0 if V!=V else V-v),round(d,1),round(ds,1),V,round(R,1),round(D,1),c[1],c[2],c[3],c[4],c[6][:45],c[7],'N',c[25] if len(c)>25 else '',c[30][:90] if len(c)>30 else '',c[33][:60] if len(c)>33 else ''))
    print(k)
    for o in sorted(out,key=lambda x:x[0])[:9]: print('  ',o[1:])
