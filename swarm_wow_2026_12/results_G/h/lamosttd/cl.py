from gx import *
g=pd.read_csv('good.csv').set_index('uid');d=pd.read_csv('mrs_gaia.csv',dtype={'dr4_source_id':'Int64'}).set_index('uid')
def f(u):
    r=d.loc[u]
    try:v=vizier_cone(r.ra,r.dec,4)
    except Exception as e:return u,'VIZ FAIL '+str(e)[:100]
    return u,v
with ThreadPoolExecutor(3) as ex:
    for u,v in ex.map(f,sys.argv[1:]):
        print('==',u,d.dr4_source_id[u],d.gp[u],len(v))
        if isinstance(v,str):print(v);continue
        for k,t in v.items():
            if any(w in (t or '').lower() for w in('binar','lamost','compact','radial','orbit','spectrosc','variab','mrs','white','x-ray','sb1','sb2','giant','rotat')):print('  ',k,'|',t[:110])
