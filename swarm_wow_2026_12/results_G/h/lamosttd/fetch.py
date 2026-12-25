import requests,sys,os,time
from concurrent.futures import ThreadPoolExecutor
u,out,n,nt=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
C=4_000_000
def f(k):
    p=f"{out}.{k:04d}"
    if os.path.exists(p):return
    a=k*C;b=min(n,a+C)-1
    for t in range(12):
        try:
            r=requests.get(u,headers={"Range":f"bytes={a}-{b}"},timeout=(20,90))
            if r.status_code==206 and len(r.content)==b-a+1:
                open(p+".t","wb").write(r.content);os.rename(p+".t",p);return
        except Exception as e: pass
        time.sleep(2+t)
    print("FAIL",k,flush=True)
with ThreadPoolExecutor(nt) as ex:list(ex.map(f,range((n+C-1)//C)))
print("done",time.time())
