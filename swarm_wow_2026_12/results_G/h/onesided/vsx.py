import requests
q={"-source":"B/vsx/vsx","-out":"OID,Name,RAJ2000,DEJ2000,Type,max,Period,Sp","-out.max":"400000","Period":"0.4..8","max":"<13","Type":"~*E*"}
r=requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",params=q,timeout=170)
open('vsx.tsv','w').write(r.text);print(r.status_code,len(r.text),r.text.count('\n'))
