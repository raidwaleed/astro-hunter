"""Observing design for Gaia DR3 4646377710523903104. Run after fetch_inputs.py."""
from pathlib import Path
import csv, json
import numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric

D = Path(__file__).resolve().parent / 'data'
obs = json.loads((D.parent/'parameters.json').read_text())
gf = obs['gf']
assert gf['GaiaEDR3'] == '4646377710523903104'
zero = 1e6*np.array([obs[b]['zero_Jy'] for b in ['VJ','VK','W1','W2']])

def star(model='H'):
    # G-normalized interpolation results from the Montreal grids.
    # Reuse the derived fluxes so the source atmosphere tables stay external.
    return np.array(obs['stellar_uJy_J_Ks_W1_W2'][model])

def write(name, rows):
    directory = Path('results')
    directory.mkdir(exist_ok=True)
    with (directory / (name+'.csv')).open('w', newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def position(t):
    # Relative apparent position in tangent-plane arcsec, J2016.0 as reference.
    ra, de = np.deg2rad([float(gf['RA_ICRS']),float(gf['DE_ICRS'])])
    x,y,z = get_body_barycentric('earth',t).xyz.to_value('AU')
    p = np.array([x*np.sin(ra)-y*np.cos(ra),
                  (x*np.cos(ra)+y*np.sin(ra))*np.sin(de)-z*np.cos(de)])
    mu = np.array([float(gf['pmRA']),float(gf['pmDE'])])
    return (mu*(t.jyear-2016)+p*float(gf['Plx']))/1000

def main():
    with open(D/'vhs_frame.csv') as f:
        frame=list(csv.DictReader(f))
    target='473201216012'
    v,=[s for s in frame if s['SrcID']==target]
    controls = [s for s in frame if s['SrcID']!=target and s['Mclass']=='-1'
                and s['Jperrbits']==s['Ksperrbits']=='0'
                and .06<=float(s['e_Ksap3'])<=.25 and float(s['e_Jap3'])<.1]
    def offset(s):
        return np.array([float(s['Ks'+a])-float(s['J'+a]) for a in ('xi','eta')])
    c = np.array([offset(s) for s in controls])
    med=np.median(c,axis=0)
    dk=offset(v)-med
    radii=np.linalg.norm(c-med,axis=1)
    high=sum(radii>=np.linalg.norm(dk))
    assert len(c)==40 and high==16
    print('Ks minus J, east and north [arcsec]',dk)
    print('Control count, count >= target, radii p50/90/95',len(c),high,np.percentile(radii,[50,90,95]))
    M=float(v['Ksap3'])
    total=zero[1]*10**(-.4*M)
    p=star()[1]
    assert np.isclose(total,49.6669420) and np.isclose(p,20.932486)
    frac=1-p/total
    print('Ks total, stellar proxy, residual [uJy], residual fraction',total,p,total-p,frac)
    print('J residual [uJy]',zero[0]*10**(-.4*float(v['Jap3']))-star()[0])
    print('Time gap [min]',abs(float(v['KsMJD'])-float(v['JMJD']))*1440)
    t0=Time(float(v['KsMJD']),format='mjd')
    # Centroid at t0 relative to the star if all nonstellar Ks belongs to one
    # fixed object, and J traces the star. The obvious clean-alignment center
    # is also reported so this noisy offset never acts as a prior detection.
    out=[]
    for date in ('2026-12-15','2027-04-05','2027-10-05','2028-10-05'):
        d=position(Time(date))-position(t0)
        shift=np.linalg.norm(d)
        if date=='2027-10-05':
            assert abs(shift-.69176454)<1e-5
        for share in (1.,.5,.25,.1):
            f=frac*share
            loc=dk/f-d
            out.append(dict(date=date,share_of_residual=share,
                predicted_Ks=M-2.5*np.log10(f),potential_source_uJy=total*f,
                motion_E=d[0],motion_N=d[1],motion=shift,
                fixed_E_if_aligned=-d[0],fixed_N_if_aligned=-d[1],
                fixed_E_corrected=loc[0],fixed_N_corrected=loc[1],
                fixed_separation=np.linalg.norm(loc),
                control_r95_scaled=np.percentile(radii,95)/f,
                unresolved_shift_const_flux=(1-f)*shift,
                lag_const_flux=f*shift))
            if share in (1,.5):
                print(date,share,'mag %.3f, fixed relative [E,N] '%out[-1]['predicted_Ks'],loc,
                      'sep %.3f, centroid shift %.3f, scaled r95 %.3f'%
                      (np.linalg.norm(loc),(1-f)*shift,out[-1]['control_r95_scaled']))
    write('sky_predictions',out)
    # Stress tests only. Vary one input at a time, then report two joint extremes.
    rows=[]
    for model,scale,dm in [('H',1,0),('He',1,0),('H',1,-1),('H',1,1),
                           ('H',.8,0),('H',1.2,0),('H',.8,-1),('H',1.2,1)]:
        mag=M+dm*float(v['e_Ksap3'])
        flux=zero[1]*10**(-.4*mag)
        residual=flux-scale*star(model)[1]
        rows.append(dict(model=model,photosphere_scale=scale,Ks_sigma_offset=dm,
            residual_uJy=residual,fraction=residual/flux,
            mag_all=-2.5*np.log10(residual/zero[1]),
            mag_half=-2.5*np.log10(.5*residual/zero[1])))
    write('sky_sensitivity',rows)
    print('Illustrative half-excess Ks limits',min(r['mag_half'] for r in rows),max(r['mag_half'] for r in rows))
    print('Stellar estimates, H then He [J, Ks, W1, W2] uJy',star(),star('He'))

if __name__ == '__main__':
    main()
