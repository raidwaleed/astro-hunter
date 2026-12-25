from lq import *;from concurrent.futures import ThreadPoolExecutor
L=pd.read_csv('lrs_big.csv').set_index('gp')
def f(i):
    r=L.loc[i];a,_=cone(r.ra,r.dec,3);d=pd.read_csv(io.StringIO(a.lstrip('\ufeff')))
    d.to_csv(f'lq_{i}.csv',index=False);return i,d
with ThreadPoolExecutor(3) as ex:
    for i,d in ex.map(f,map(int,sys.argv[1:])):
        print(i);print(d.sort_values('lmjd')[['obsid','lmjd','planid','spid','fiberid','dist_arcsec','snrg','snri','subclass','fibertype','offsets','rv','rv_err','teff','logg','feh','gaia_g_mean_mag']].round(2).to_string())
