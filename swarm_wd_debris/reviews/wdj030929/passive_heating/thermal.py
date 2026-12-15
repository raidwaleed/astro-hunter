"""Conditional two-band experiment, separate from the Ks astrometric test."""
import csv
from fractions import Fraction
import numpy as np
from scipy.constants import h,c,k,parsec,G
from astropy.constants import M_sun,R_sun
from scipy.optimize import brentq
from sky import D,obs,gf,star,zero,write

P=1440/obs['gaia_freq_d']
def rl(m2=.075,period=P,m1=float(gf['MassH'])):
    # Equivalent-volume Roche lobe of the putative secondary in solar units.
    a=(G*M_sun.value*(m1+m2)*(period*60/(2*np.pi))**2)**(1/3)/R_sun.value
    v=(m2/m1)**(1/3)
    return a*.49*v*v/(.6*v*v+np.log1p(v))

def table(b):
    with open(D/(b+'.csv')) as r:
        pairs=[(int(float(row['angstrom'])),Fraction(row['response'])) for row in csv.DictReader(r)]
    assert all(a[0]+100==z[0] for a,z in zip(pairs,pairs[1:]))
    assert all(t>0 for _,t in pairs)
    # The spacing in wavelength is constant. Convert dnu to dlambda.
    return {x:y/(x*x*(2 if i in (0,len(pairs)-1) else 1)) for i,(x,y) in enumerate(pairs)}

def verify_convexity(a,b):
    # Check discrete passband convexity by summation by parts. For Planck
    # derivatives g_i = dB_i/dT, h_i = d(log g_i)/dT and wavelengths i < j,
    # (g_j/nu_j^2)*(h_i-h_j) is nonnegative and nondecreasing with j.
    # Positive suffix sums of (a_i b_j - b_i a_j)*nu_j^2 thus suffice
    # for the slope dW1/dW2 to increase. This only covers the discrete
    # model with common temperature weights and grey emission.
    # Only the nodes in both bands can have reversed transmission ratios.
    common=sorted(a.keys() & b.keys())
    assert max(a.keys()-b.keys())<min(common) and min(b.keys()-a.keys())>max(common)
    pairs=0
    suffixes=0
    for x in common:
        s=Fraction(0)
        for y in sorted((j for j in b if j>x),reverse=True):
            d=a[x]*b[y]-b[x]*a.get(y,0)
            s+=d/(y*y)
            pairs+=int(d<0)
            suffixes+=1
            assert s>0
    print('Non-monotone pairs in overlap, positive suffixes checked',pairs,suffixes)

def band(b,weights):
    ref=obs[b]['ref_A']
    x=np.array(list(weights),dtype=float)
    a=np.array(list(weights.values()),dtype=float)
    a/=np.dot(a,(x/ref)**2)
    return c/(x*1e-10),a,c/(ref*1e-10)

raw=[table(b) for b in ('W1','W2')]
bands=[band(b,w) for b,w in zip(('W1','W2'),raw)]
def planck(n,T):
    return (2*h/c**2)*n**3/np.expm1(h*n/(k*T))
def intensity(i,T):
    nu,w,_=bands[i]
    return w@planck(nu,T)
def shape(T):
    return np.array([intensity(i,T) for i in range(2)])
def unit(T,plx):
    return np.pi*shape(T)*1e32*(R_sun.value*plx/(1000*parsec))**2

def calibration():
    # Wright et al. 2010, Table 1. fc for constant Fnu and specific temperatures.
    tests=[(.9907,.9935),(1.0084,1.0066), (1.1316,1.0229),(1.0263,.9919),
           (.9884,.9853),(.9801,.9877)]
    calc=[[w.sum() for n,w,r in bands],[w@((n/r)**2) for n,w,r in bands]]
    for T in [400,566,800,1131]:
        calc.append([intensity(i,T)/planck(r,T) for i,(_,_,r) in enumerate(bands)])
    error=np.max(np.abs(np.array(calc)-tests))
    assert error<.000051
    print('Maximum difference vs Wright et al. Table 1',error)

def solve(f,plx,m1,m2,period):
    u,v=f
    T=brentq(lambda t:intensity(0,t)/intensity(1,t)-u/v,100,1e5)
    radius=np.sqrt(u/unit(T,plx)[0])
    L=rl(m2,period,m1)
    Tb=brentq(lambda t:L**2*unit(t,plx)[0]-u,100,1e5)
    cap=L**2*unit(Tb,plx)[1]
    # Independent evaluation using the brightness temperatures of the two
    # bands separately and the minimum period required for a filled sphere.
    Tw2=brentq(lambda t:L**2*unit(t,plx)[1]-v,100,1e5)
    assert np.allclose(radius**2*unit(T,plx),f,rtol=1e-10)
    assert (radius>L)==(v>cap)==(Tw2>Tb)
    return dict(W1_ex=u,W2_ex=v,T_equal_K=T,equivalent_Rsun=radius,
                lobe_Rsun=L,Tb_W1=Tb,Tb_W2=Tw2,max_W2_at_W1=cap,
                W2_minus_limit=v-cap,fraction_over=max(0,(v-cap)/v),
                min_period_minutes=period*(radius/L)**1.5)

def measurements():
    a,w,d=obs['wise'],obs['cat'],obs['dr10']
    aw=np.array([float(a[x]) for x in ['W1mag','W2mag']])
    cw=np.array([float(w[x]) for x in ['W1mproPM','W2mproPM']])
    nb=np.array([d['flux_w1'],d['flux_w2']])
    vega=lambda m:zero[2:]*10**(-.4*m)
    return {'AllWISE':vega(aw),'CatWISE':vega(cw),
            'DR10':vega(22.5-2.5*np.log10(nb)-[2.699,3.339]),
            'AllWISE_fainter_W2_1sigma':vega(aw+[0,float(a['e_W2mag'])]),
            'DR10_native_AB':3.631*nb}

def main():
    verify_convexity(*raw)
    calibration()
    print('Period',P,'min, lobe radii for .03 .05 .075 solar masses',*[rl(i) for i in [.03,.05,.075]])
    rows=[]
    for name,total in measurements().items():
        for model in ['H','He']:
            m1=float(gf['Mass'+model])
            for dplx in [0,-2,2]:
                plx=float(gf['Plx'])+dplx*obs['sigma_plx_mas']
                for m in (.03,.05,.075):
                    for factor in (1,2):
                        result=solve(total-star(model)[2:],plx,m1,m,P*factor)
                        row=dict(scenario=name,model=model,plx_mas=plx,M1_solar=m1,M2_solar=m,
                                 period_min=P*factor,**result)
                        rows.append(row)
                        if m==.075 and dplx==0 and model=='H' and factor==1:
                            print(name,{a:round(float(v),4) for a,v in result.items()})
    write('conditional_grid',rows)
    assert len(rows)==180
    base=[r for r in rows if r['model']=='H' and r['M2_solar']==.075 and r['period_min']==P
          and r['plx_mas']==float(gf['Plx'])]
    write('conditional_central',base)
    # Pressure test with actual two-temperature mixtures sharing weights.
    rng=np.random.default_rng(20261215)
    for _ in range(250):
        t1,t2=rng.uniform(300,3500,2)
        f=rng.random()
        y=f*shape(t1)+(1-f)*shape(t2)
        fit=brentq(lambda t:intensity(0,t)-y[0],200,4000)
        assert y[1] <= intensity(1,fit)*(1+1.e-12)
    print('All grid rows and 250 matched-temperature mixtures passed.')

if __name__=='__main__':
    main()
