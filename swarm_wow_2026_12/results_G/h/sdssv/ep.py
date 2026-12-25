import sys; sys.path.insert(0,'/home/user/astro-hunter/swarm_wow_2026_12')
from tools import *
import pickle
r=epoch([4835899632154347520,2121629147470776704,303768056000635776],'EPOCH_PHOTOMETRY'); pickle.dump(r,open('ep.pkl','wb')); print(type(r),str(r)[:1500])
