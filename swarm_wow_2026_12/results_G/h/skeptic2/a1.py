from t import *
pd.set_option('display.width',200,'display.max_rows',500)
d=gaia("select * from gaiadr4.gaia_source where source_id=120581932685904128"); d.T.to_csv('a_src.csv'); print(d.T.dropna().to_string())
print(dr4_lists(120581932685904128))
