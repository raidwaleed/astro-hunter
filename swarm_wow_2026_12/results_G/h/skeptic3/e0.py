import re
s=open('dl.py').read()
s=s.replace("T={","T={'E':(225.8725159,68.5482522,11),"); open('dl2.py','w').write(s.replace("'ADCB'","'E'"))
