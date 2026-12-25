import requests,re,html
from concurrent.futures import ThreadPoolExecutor
def f(a):
    for u in(f'https://arxiv.org/html/{a}',f'https://ar5iv.labs.arxiv.org/html/{a}'):
        try:
            r=requests.get(u,timeout=50)
            if r.ok and len(r.text)>20000:return a,r.text
        except Exception:pass
    return a,None
with ThreadPoolExecutor(6) as ex:
    for a,h in ex.map(f,['2612.21716','2612.09075','2612.30798','2612.33854','2612.15890','2608.06453','2612.29369','2601.15619','2308.03255','2609.30764']):
        if not h:print(a,'NO TEXT');continue
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h)))
        print(a,len(t),'ID' if '120581932685904128' in t else '',[t[max(0,m.start()-60):m.end()+90] for m in re.finditer(r'J?0328[0-5]\d|1205819|52\.015|129\.[789]\d*',t)][:4],set(re.findall(r'https?://[^"\s<>]*(?:zenodo|github\.com|github\.io|huggingface)[^"\s<>]*',h))-{'https://github.com/arXiv/html_feedback/issues'})
