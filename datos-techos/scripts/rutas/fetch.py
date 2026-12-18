import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow as pa, json, os, sys, concurrent.futures as cf
s3=fs.S3FileSystem(anonymous=True,region='us-west-2')
IDX=json.load(open(os.path.join(os.path.dirname(__file__),'cache/rgindex.json')))
COLS=['id','names','class','subclass','subtype','connectors','geometry','bbox','routes']
def fetch(name,x0,y0,x1,y1):
    out=f'cache/seg-{name}.parquet'
    if os.path.exists(out): return pq.read_table(out)
    rgs=[r for r in IDX if r[2]<=x1 and r[4]>=x0 and r[3]<=y1 and r[5]>=y0]
    def rd(r):
        t=pq.ParquetFile(r[0],filesystem=s3).read_row_group(r[1],columns=COLS)
        bb=t.column('bbox')
        m=pc.and_(pc.and_(pc.less_equal(pc.struct_field(bb,'xmin'),x1),pc.greater_equal(pc.struct_field(bb,'xmax'),x0)),
                  pc.and_(pc.less_equal(pc.struct_field(bb,'ymin'),y1),pc.greater_equal(pc.struct_field(bb,'ymax'),y0)))
        t=t.filter(m)
        return t.filter(pc.equal(t.column('subtype'),'road'))
    with cf.ThreadPoolExecutor(8) as ex: ts=list(ex.map(rd,rgs))
    t=pa.concat_tables(ts)
    pq.write_table(t,out); return t
if __name__=='__main__':
    import time;t0=time.time()
    t=fetch('test',-3.40,37.00,-3.28,37.10); print(t.num_rows,time.time()-t0)
    print(pc.value_counts(t.column('class')))
