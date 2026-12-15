"""Test a narrowly defined passive-heating explanation. Run after fetch_inputs.py. No period fit."""
import csv, itertools
import numpy as np
from scipy.constants import G, parsec, h, c, sigma
from scipy.optimize import brentq
from astropy.constants import M_sun
from sky import D, gf, obs, write
P=1440/obs['gaia_freq_d']
target=gf['GaiaEDR3']
def read(name):
    with (D/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def ok(z,b='G'):
    return z[b+'rVFlag']=='0' and z['F'+b]!='' and (b=='G' or z[b+'rFlag']=='0')
def calc_pair(x,y):
    a={'time1':float(x['TimeG']),'time2':float(y['TimeG']),
       'id1':x['TransitID'],'id2':y['TransitID'],
       'dt_min':(float(y['TimeG'])-float(x['TimeG']))*1440,
       'noisy_count':int(x['noisyFlag'])+int(y['noisyFlag'])}
    for b in ('G','BP','RP'):
        vals={v+b:None for v in ('delta_','sigma_','ratio_','delta_mag_','sigma_mag_')}
        if ok(x,b) and ok(y,b):
            f,g=[float(z['F'+b]) for z in (x,y)]
            e,u=[float(z['e_F'+b]) for z in (x,y)]
            vals['delta_'+b]=g-f
            vals['sigma_'+b]=np.hypot(e,u)
            if f>0 and g>0:
                vals['ratio_'+b]=g/f
                vals['delta_mag_'+b]=-2.5*np.log10(g/f)
                vals['sigma_mag_'+b]=2.5/np.log(10)*np.hypot(e/f,u/g)
                if x[b+'mag'] and y[b+'mag']:
                    assert abs(vals['delta_mag_'+b]-(float(y[b+'mag'])-float(x[b+'mag'])))<.00001
        a.update(vals)
    a['all_three']=all(a['delta_'+b] is not None for b in ('G','BP','RP'))
    if a['all_three'] and min(a['ratio_BP'] or 0,a['ratio_RP'] or 0)>0:
        a['change_BP_minus_RP']=a['delta_mag_BP']-a['delta_mag_RP']
        a['formal_color_error']=np.hypot(a['sigma_mag_BP'],a['sigma_mag_RP'])
    else:
        a['change_BP_minus_RP']=a['formal_color_error']=None
    return a

def groups():
    rows=read('epochs')
    assert len(rows)==48 and all(x['Source']==target for x in rows)
    epochs=sorted([x for x in rows if ok(x)],key=lambda r:float(r['TimeG']))
    assert len(epochs)==44
    short=[calc_pair(x,y) for x,y in itertools.combinations(epochs,2)
           if 0<(float(y['TimeG'])-float(x['TimeG']))*1440<=360]
    write('short_pairs',short)
    tri=[p for p in short if p['all_three']]
    clean=[p for p in tri if p['noisy_count']==0]
    print('Pairs <= 6h / all bands / all bands without noisy G',len(short),len(tri),len(clean))
    assert len(short)==15 and len(tri)==7 and len(clean)==2
    for p in sorted(tri,key=lambda a:abs(a['delta_G']),reverse=True):
        print('%.6f dt %.2f noisy %d dG %.1f dBP %.1f dRP %.1f'%(p['time1'],p['dt_min'],
              p['noisy_count'],p['delta_G'],p['delta_BP'],p['delta_RP']))
    selected=max(clean,key=lambda row:abs(row['delta_G']))
    assert selected['id1']=='67186111025525500' and selected['id2']=='67190203317916049'
    print('Highlighted pair',selected)
    return selected,short

def compare(short):
    # Variable-source sample. Tests gross field-level offsets only.
    field=read('field')
    ids=sorted(set(r['Source'] for r in field))
    assert len(ids)==18
    matches=[]
    for p in short:
        for name in ids:
            rows=[r for r in field if r['Source']==name and ok(r) and r['TimeG']]
            near=[[r for r in rows if abs(float(r['TimeG'])-p[t])*86400<=60]
                  for t in ('time1','time2')]
            if not all(len(item)==1 for item in near):
                continue
            x,y=[item[0] for item in near]
            change=float(y['Gmag'])-float(x['Gmag'])
            if name==target:
                assert abs(change-p['delta_mag_G'])<.00001
            matches.append(dict(target_time=p['time1'],Source=name,is_target=name==target,
                distance_arcsec=x['_r'],G1=x['Gmag'],G2=y['Gmag'],delta_mag=change,
                noisy_count=int(x['noisyFlag'])+int(y['noisyFlag'])))
    assert sum(m['is_target'] for m in matches)==len(short)
    write('field_pairs',matches)
    for t in (2611.868837,2674.073717):
        a=[m for m in matches if not m['is_target'] and m['target_time']==t]
        d=[m['delta_mag'] for m in a]
        print('Other available sources at',t,'N',len(a),'min/median/max dG mag',
              np.round([min(d),np.median(d),max(d)],4),'unflagged G pairs',sum(m['noisy_count']==0 for m in a))

def response():
    # Solve for effective area using Riello et al. Eq. 7 & Table 3, AB zero point.
    x,S=np.loadtxt(D/'GaiaG.csv',delimiter=',',skiprows=1).T
    x*=1.e-10
    assert np.all(np.diff(x)>0) and min(S)>=0
    # Constant f_nu = 3631 Jy. Electron rate = A f_nu/h * integral(S/lambda).
    A=10**(.4*25.8010)*h/(3631e-26*np.trapezoid(S/x,x))
    assert abs(A/.7278-1)<.001
    # A conservative upper rectangle for a piecewise linear passband.
    cap=A*np.max(x[1:]*np.maximum(S[:-1],S[1:]))/(h*c)
    peak=A*np.max(x*S)/(h*c)
    assert cap<1.85e18
    print('G effective area m2',A,'peak sample nm',x[np.argmax(x*S)]*1e9,
          'kappa sample and conservative interpolation bound',peak,cap)
    return cap

# In units of separation a, use the secondary as origin and the primary at x=1.
# Up to a constant the positive rotating potential is
# q/r + (1 + r^2 - 2x)^(-1/2) + (1+q)(x^2+y^2)/2 - x.
# On a sphere of radius r<1, the quadratic term is maximal at z=0.
# The remaining x-dependent term is convex, with the larger endpoint at x=r.
# At r=r_L1 the potential on this sphere is therefore <= its value at L1,
# enclosing the inner secondary lobe. The axial derivative below increases
# with r and decreases with q. Hence r_L1(q) <= r_L1(.1) for 0<q<=.1.
def l1(q):
    return brentq(lambda r:-q/r**2+1/(1-r)**2+(1+q)*r-1,1e-6,.9999)
def intercepted(r):
    return .5*(1-np.sqrt(1-r*r))
def energy(pair,kappa):
    # Spherical isotropic primary, detached synchronous circular Roche geometry,
    # instantaneous passive reprocessing, local Lambert law, no line-of-sight loss.
    delta=abs(pair['delta_G'])
    rows=[]
    for model in ['H','He','hot_sensitivity']:
        if model.startswith('hot'):
            T,g,m1=13160.487,8.76653425,1.07006077
        else:
            T,g,m1=[float(gf[key+model]) for key in ['Teff','logg','Mass']]
        r1=np.sqrt(G*m1*M_sun.value/10**(g-2))
        for z in (0,-2,2):
            dist=1000*parsec/(float(gf['Plx'])+z*obs['sigma_plx_mas'])
            fbol=sigma*T**4*(r1/dist)**2
            for q in [.03/m1,.05/m1,.075/m1,.1,.2,.4]:
                m2=q*m1
                for period in (80,82.824357,P,2*P):
                    a=(G*m1*M_sun.value*(1+q)*(period*60/(2*np.pi))**2)**(1/3)
                    L=l1(q)
                    # Enlarge the enclosing sphere by the radius of the primary.
                    frac=intercepted(L+r1/a)
                    limit=4*frac*fbol*kappa
                    rv=.49*q**(2/3)/(.6*q**(2/3)+np.log1p(q**(1/3)))
                    simple=4*intercepted(rv)*fbol*kappa
                    if model!='hot_sensitivity' and q<=.1:
                        assert fbol<1.32e-15 and r1/a<.020 and L<.283 and limit<230
                    rows.append(dict(model=model,M1=m1,M2=m2,q=q,T_K=T,logg=g,plx_offset_sigma=z,
                        period_min=period,bolometric_W_m2=fbol,R1_over_a=r1/a,rL1_over_a=L,
                        max_intercept_frac=frac,G_limit_e_s=limit,example_volume_sphere_e_s=simple,
                        min_required_Fbol_W_m2=delta/(4*frac*kappa),ratio_to_max=delta/limit))
                    if z==0 and abs(m2-.075)<1.e-7 and period==P:
                        print(model,'at M2=.075, trial P. bolometric flux %.4g, R1/a %.5f, L1/a %.5f, intercepted <= %.5f, G <= %.2f, volume-sphere %.2f'%
                              (fbol,r1/a,L,frac,limit,simple))
    assert l1(.1)<.283
    # Test geometric constants at the extreme mass ratios and shortest period.
    for r in rows:
        if r['model'] in ['H','He']:
            m1=r['M1']
            check_R1=np.sqrt(G*m1*M_sun.value/10**(r['logg']-2))
            a0=(G*m1*M_sun.value*(80*60/(2*np.pi))**2)**(1/3)
            assert check_R1/a0<.020
    # Spherical primary. Every intercepted ray lies in a cone with
    # sin(half_angle) <= (r_L1 + R1/a). A Lambertian patch of power dL
    # sends <= dL/pi per steradian, i.e. <=4 times the isotropic average.
    # No direct-light changes, energy storage or directional beaming.
    box=4*intercepted(.303)*1.32e-15*1.85e18
    assert box<230
    print('Rounded envelope across the two reference models',box,
          'observed rise, minimum bolometric flux for box geometry',delta,
          delta/(4*intercepted(.303)*1.85e18))
    write('power_grid',rows)
    write('limit',[dict(
        id1=pair['id1'], id2=pair['id2'], pair_delta_G=pair['delta_G'],
        formal_error=pair['sigma_G'], q_max=.1, period_min_floor=80,
        L1_over_a_upper=.283, R1_over_a_upper=.020,
        fbol_upper_W_m2=1.32e-15, response_upper=1.85e18,
        response_from_curve=kappa, fraction_upper=intercepted(.303),
        G_ceiling_e_s=box, required_fbol_W_m2=delta/(4*intercepted(.303)*1.85e18)
    )])
    # Verify that the L1 sphere encloses the secondary lobe. Numerical audit of
    # the analytical angular maximum described above l1(), excluding singularities.
    for q in [.001,.02,.08,.1,.2,.5]:
        r=l1(q)
        x=np.linspace(-r,r,3001)
        phi=1./np.sqrt(1+r*r-2*x)-x
        assert max(phi)<=phi[-1]+1.e-13

if __name__=='__main__':
    pair,short=groups()
    compare(short)
    energy(pair,response())
