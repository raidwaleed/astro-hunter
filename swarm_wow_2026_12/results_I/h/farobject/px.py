import re,sys;t=open(sys.argv[1]).read()
for e in t.split('<entry>')[1:]:
  g=lambda k:re.sub(r'\s+',' ',re.search('<%s>(.*?)</%s>'%(k,k),e,re.S).group(1))
  print(g('published')[:10],g('id')[-12:],g('title')[:130])
