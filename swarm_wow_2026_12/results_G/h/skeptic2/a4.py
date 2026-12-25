from t import *
import concurrent.futures as cf
J=[]
for n,(r,d) in dict(A=(52.01533,29.47381)).items():
    J+=[(n,'irsa',f"select designation,j_m,j_cmsig,h_m,h_cmsig,k_m,k_cmsig,ph_qual from fp_psc where 1=contains(point('ICRS',ra,dec),circle('ICRS',{r},{d},0.001))"),
        (n,'irsa',f"select designation,w1mpro,w1sigmpro,w2mpro,w2sigmpro,w3mpro,w3sigmpro,w4mpro,cc_flags,ph_qual from allwise_p3as_psd where 1=contains(point('ICRS',ra,dec),circle('ICRS',{r},{d},0.001))"),
        (n,'heasarc',f"select name,ra,dec,count_rate from rass2rxs where 1=contains(point('ICRS',ra,dec),circle('ICRS',{r},{d},0.02))")]
def f(j):
    try: return j,tap(j[1],j[2],budget_s=80).to_string()
    except Exception as e: return j,'FAIL '+repr(e)[:200]
V=[(k,s,r,d) for k,r,d in (('A',52.01533,29.47381),('B',323.96681,37.23934),('C',93.88867,83.01952),('D',170.13362,-46.97504)) for s in ('II/335','B/vsx/vsx','J/A+A/662/A40','J/A+A/666/A182')]
def g(j):
    try: x=vizier_rows(j[1],j[2],j[3],8,3); return j,'\n'.join(l[:600] for l in x.splitlines() if l and l[0]!='#')
    except Exception as e: return j,'FAIL '+repr(e)[:150]
with cf.ThreadPoolExecutor(5) as x:
    F=[x.submit(f,j) for j in J]+[x.submit(g,j) for j in V]
    for q in cf.as_completed(F): a,b=q.result(); print('==',a,'\n',b,flush=True)
