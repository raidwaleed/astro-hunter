import pandas as pd, pyarrow.parquet as pq
P='../../shared/sbdb.parquet'
print(pq.ParquetFile(P).schema.names)
