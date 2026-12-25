import zipfile,re
z=zipfile.ZipFile('zen/25558495.zip')
ids=['2058001302926573568','4463278341254993920','3302538209462061696','2405493294227579392','5125012679920173952','1949350621882884224','1846405001739893376','2377863773908424448']
for i in z.infolist():
    if re.search('csv|md$|json|txt',i.filename):
        print(i.filename,i.file_size)
        with z.open(i) as f:
            hd=None
            for l in f:
                l=l.decode('latin1'); hd=hd or l
                for k in ids:
                    if k in l:
                        if ',' in hd: print('   ',k,{a:b for a,b in zip(hd.strip().split(','),l.strip().split(',')) if re.search('per|p_|fap|verd|class|tier|status|min|power|freq|cat',a,re.I)})
                        else: print('   ',l[:300])
