import os,re,csv,sys,json,subprocess
csv.field_size_limit(10**9)
B='/home/user/';R=['fergmolina/tess-transit-candidates','aidenn8/tess-planet-search','samzuzcala-netizen/tesshunter']
P=.8921262;IDS={410308061,1923244057,1923244115,410308059};rx=re.compile(r'(?i)tic[\s_\-:="\']*(?:id)?[\s_\-:="\']*0*(\d{4,11})')
for r in R:
    S=set();hit=[];nf=0;pdf=0;bad=[]
    for d,ds,fs in os.walk(B+r):
        ds[:]=[x for x in ds if x!='.git']
        for f in fs:
            p=os.path.join(d,f);nf+=1;S|={int(x) for x in rx.findall(os.path.relpath(p,B))}
            if f.endswith('.pdf'):
                q=subprocess.run(['pdftotext',p,'-'],capture_output=True);t=q.stdout.decode('utf8','ignore');pdf+=len(t)>200
                if len(t)<200:bad.append(f)
            elif f.endswith(('.png','.npz','.npy')):continue
            else:t=open(p,errors='ignore').read()
            S|={int(x) for x in rx.findall(t)}
            if f.endswith('.csv'):
                rows=list(csv.reader(t.splitlines()))
                if rows:
                    h=[c.strip().lower() for c in rows[0]];ti=[i for i,c in enumerate(h) if c in('tic','tic_id','ticid','target','id')];pi=[i for i,c in enumerate(h) if re.match(r'(p|per|period|p_d)(_|$)|.*period',c)]
                    for w in rows[1:]:
                        n=None
                        for i in ti:
                            try:n=int(float(w[i]));S.add(n)
                            except Exception:pass
                        for i in pi:
                            try:v=float(w[i])
                            except Exception:continue
                            for k in(.5,1,2,3):
                                if abs(v/(P*k)-1)<2e-4:hit.append((n,v,k,f))
            for v in re.findall(r'(?i)period[a-z_]*["\']?\s*[:=]\s*([0-9.]+)',t):
                try:v=float(v)
                except ValueError:continue
                for k in(.5,1,2,3):
                    if v and abs(v/(P*k)-1)<2e-4:hit.append((os.path.relpath(p,B+r)[-60:],v,k))
    print('##',r,'files',nf,'stars named',len(S),'ours:',S&IDS,'pdf read',pdf,'unreadable pdf',bad);print('   period matches',sorted(set(map(str,hit)))[:12])
    open('gh3/'+r.split('/')[0]+'_tics.txt','w').write('\n'.join(map(str,sorted(S))))
