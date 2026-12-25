import requests,io,sys,time,pyarrow.parquet as pq
class RF(io.RawIOBase):
    def __init__(s,url,size=None):
        s.u=url;s.p=0;s.S=requests.Session()
        s.n=size or int(s.S.head(url,timeout=30).headers['Content-Length'])
    def seekable(s):return True
    def readable(s):return True
    def seek(s,o,w=0):
        s.p={0:o,1:s.p+o,2:s.n+o}[w];return s.p
    def tell(s):return s.p
    def size(s): return s.n
    def read(s,n=-1):
        if n<0:n=s.n-s.p
        if n==0:return b''
        for k in range(6):
            try:
                r=s.S.get(s.u,headers={'Range':f'bytes={s.p}-{s.p+n-1}'},timeout=60)
                if r.status_code==206:
                    s.p+=len(r.content);return r.content
            except requests.RequestException: pass
            time.sleep(1+k)
        raise IOError(s.u)
    def readinto(s,b):
        d=s.read(len(b));b[:len(d)]=d;return len(d)
