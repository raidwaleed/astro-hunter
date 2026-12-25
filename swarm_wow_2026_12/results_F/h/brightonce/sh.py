import pandas as pd,sys
pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
r=pd.read_csv(sys.argv[1]); print(r[['source_id','ra','dec','b','G','bp_rp','MG','poe','ruwe','radial_velocity','ag','abp','arp','mjd0','dur','visits']].round(4).to_string())
