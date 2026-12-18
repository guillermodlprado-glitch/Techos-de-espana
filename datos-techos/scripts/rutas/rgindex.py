import pyarrow.fs as fs, pyarrow.parquet as pq, json, concurrent.futures as cf
s3=fs.S3FileSystem(anonymous=True,region='us-west-2')
b='overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment/'
fl=[f.path for f in s3.get_file_info(fs.FileSelector(b))]
def idx(p):
    md=pq.ParquetFile(p,filesystem=s3).metadata
    names=[md.schema.column(i).path for i in range(md.num_columns)]
    ci={n:names.index('bbox.'+n) for n in ['xmin','ymin','xmax','ymax']}
    out=[]
    for r in range(md.num_row_groups):
        rg=md.row_group(r); s={k:rg.column(i).statistics for k,i in ci.items()}
        out.append([p,r,s['xmin'].min,s['ymin'].min,s['xmax'].max,s['ymax'].max])
    return out
res=[]
with cf.ThreadPoolExecutor(8) as ex:
    for o in ex.map(idx,fl): res+=o
# keep those touching Spain+Canarias
sp=[x for x in res if x[4]>-19 and x[2]<5 and x[5]>27 and x[3]<44.5]
json.dump(sp,open('cache/rgindex.json','w'))
print(len(res),len(sp))
