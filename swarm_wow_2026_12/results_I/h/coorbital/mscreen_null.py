import sys
src=open('pass1c.py').read().replace("scr=part=='null'","scr=True").replace("integrator='mercurius'","integrator='whfast'").replace('sgn*4.0','sgn*6.0')
src=src.replace("EP=2461200.5\n","EP=2461200.5\nt=t[t.epoch==EP].reset_index(drop=True)\n",1).replace("s.move_to_com()","s.move_to_com()").replace("s.integrate(sgn*k*st,exact_finish_time=1)","s.integrate(sgn*k*st)")
src=src.replace("out[k]=","s.synchronize();out[k]=") if False else src
sys.argv=['x','M','1500','nullscr','1'];exec(src)
