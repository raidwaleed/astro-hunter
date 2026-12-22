import requests,time,sys
B='https://gea.esac.esa.int/tap-server/tap/async'
def run(q,n=16):
    r=requests.post(B,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=q),timeout=40,allow_redirects=False);u=r.headers.get('location')
    if not u:return f'no job {r.status_code}'
    p=''
    for i in range(n):
        time.sleep(5);p=requests.get(u+'/phase',timeout=30).text
        if p in('COMPLETED','ERROR'):break
    if p=='COMPLETED':return requests.get(u+'/results/result',timeout=40).text
    x=requests.get(u+'/error',timeout=40).text if p=='ERROR' else ''
    i=x.find('Cannot');return p+' '+x[i:i+400]
if __name__=='__main__':
    for q in sys.argv[1:]:print(run(q)[:3000],flush=True)
