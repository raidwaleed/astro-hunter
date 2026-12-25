import sys,re,html
s=open(sys.argv[1],errors='ignore').read()
s=re.sub(r'(?s)<(script|style|svg).*?</\1>','',s)
s=re.sub(r'(?s)<math[^>]*alttext="([^"]*)".*?</math>',r' $\1$ ',s)
s=re.sub(r'</(p|tr|h\d|div|li)>','\n',s);s=re.sub(r'</t[dh]>',' | ',s)
s=html.unescape(re.sub(r'<[^>]+>','',s));s=re.sub(r'[ \t]+',' ',s);s=re.sub(r'\n\s*\n+','\n',s)
open(sys.argv[2],'w').write(s)
