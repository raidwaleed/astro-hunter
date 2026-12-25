import requests,sys
P={'P2447040':'196.57399 +53.65201','P2455498':'260.0219 +53.9508','P31715':'159.9288 -0.7079'}
S={'J/ApJS/243/21':'Liu19 BLAGN','J/ApJ/670/92':'Greene07','J/ApJS/234/23':'Assef18','J/ApJS/252/32':'MIRONG','J/A+A/695/A228':'Flaires','J/ApJS/258/21':'Wang22?','J/ApJ/859/8':'ChangLook','J/MNRAS/391/785':'Sy','J/ApJS/249/3':'vv','VII/294':'MILLIQUAS v8','VII/258':'VCV','J/ApJ/763/111':'Stern/Reines','J/AJ/144/144':'S4/AGN','II/328/allwise':'AllWISE'}
for n,c in P.items():
    for s,l in S.items():
        try:
            t=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':s,'-c':c,'-c.rs':'5','-out.max':'3'},timeout=20).text
            L=[x for x in t.splitlines() if x and x[0]!='#']; e=[x for x in t.splitlines() if 'rror' in x or '****' in x]; print(n,l,L[3:5] if len(L)>3 else 'no row',e[:1],flush=True)
        except Exception as x: print(n,l,'FAIL',str(x)[:60],flush=True)
