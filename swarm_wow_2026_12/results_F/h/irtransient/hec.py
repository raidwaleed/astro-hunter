import pandas as pd
def hec():
    h=pd.read_csv('hecate.tsv',sep='\t',comment='#',skip_blank_lines=True,low_memory=False).iloc[2:]
    for c in h.columns: h[c]=pd.to_numeric(h[c],errors='coerce')
    return h.dropna(subset=['RAJ2000','DEJ2000']).reset_index(drop=True)
