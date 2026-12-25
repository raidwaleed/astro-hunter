import re
s=open('q.py').read()
s=s.replace("[(6,10),(10,11.2),(11.2,12.0),(12.0,12.5)]","eval(sys.argv[2])").replace("f'q_{side}.csv'","f'q_{side}_b.csv'")
open('q_b.py','w').write(s)
