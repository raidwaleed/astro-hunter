import sys,re,html
t=open(sys.argv[1],errors='ignore').read()
t=re.sub(r'<annotation.*?</annotation>|<(script|style).*?</\1>',' ',t,flags=re.S); t=re.sub('</tr>','\n',t); t=html.unescape(re.sub('<[^>]+>',' ',t))
t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t); open(sys.argv[1][:-4]+'txt','w').write(t); print(len(t))
