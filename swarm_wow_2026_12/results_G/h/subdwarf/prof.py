import cProfile,pstats,sys,glob;sys.argv=['x','0','1','1']
import search
fs=sorted(glob.glob('lc/*.npz'))[40:50]
cProfile.run('[search.one(f) for f in fs]','pf');pstats.Stats('pf').sort_stats('tottime').print_stats(12)
