import requests,time
# Is the TAP pool at noirlab back?
for q in ["select top 2 ra,dec,z from sdss_dr17.specobj where ra between 146.0 and 146.02 and dec between 7 and 8"]:
    for i in range(3):
        try:r=requests.post('https://datalab.noirlab.edu/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=30);print(r.status_code,r.text[:200].replace('\n',' '))
        except Exception as e:print(str(e)[:80])
        time.sleep(5)
