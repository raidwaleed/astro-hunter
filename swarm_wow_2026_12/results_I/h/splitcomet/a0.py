import pyarrow.parquet as pq, pandas as pd
f=pq.ParquetFile('../../shared/sbdb.parquet');print(f.schema_arrow)
c=pd.read_parquet('../../shared/sbdb.parquet',columns=['full_name','pdes','spkid','kind','class','q','e'] if 'kind' in f.schema_arrow.names else ['full_name','pdes','spkid','class','q','e'])
print(len(c));print(c['class'].value_counts())
