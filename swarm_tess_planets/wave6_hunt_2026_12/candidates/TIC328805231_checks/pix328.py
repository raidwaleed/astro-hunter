import pixels,json,numpy as np
P,T0=18.5057065,1615.0110208
r=pixels.locate(328805231,211.28797484,-48.36517009,14.475683,P,T0,.036,55000,[11,38,65,101,102])
r=r if isinstance(r,dict) else {'r':r}
for k,v in r.items():print(k,str(v)[:900])
