import pandas as pd,sys
def load():
    R=[]
    for f,t in(('streamfulldata2026','full'),('streampending2026','pending'),('streamremovedfinally2026','removed')):
        for l in open(f'/tmp/claude-0/s/703135925861/scratchpad/wow/h/meteors/dl/{f}.txt',encoding='latin1'):
            if l.startswith('"'):
                p=[x.strip().strip('"').strip() for x in l.rstrip().split('"|"')]
                R.append([t]+p[:27]+[p[-1][:0]]+[p[-1]])
    return R
if __name__=='__main__':
    for r in load()[:2]:print(list(enumerate(r)))
