from pq import *
b="https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
L=[l.split() for l in open('sizes.txt')]
B=[x for x in L if 'region=B' in x[0]]
for p,s in B[:2]+B[-1:]:
    f=pq.ParquetFile(RF(b+p[2:],int(s))); m=f.metadata
    print(p,m.num_rows,m.num_row_groups)
    g=m.row_group(0)
    for j in range(g.num_columns):
        c=g.column(j)
        if p==B[0][0] or c.path_in_schema=='source_id': print(j,c.path_in_schema,c.total_compressed_size,c.statistics and (c.statistics.min,c.statistics.max),c.has_offset_index)
