import json,os,time,urllib.request,urllib.parse,io,sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
UA={'User-Agent':'PeakIllustrations/1.0 (generic research client)'}
R=json.load(open('photos/rank.json')); I=json.load(open('photos/info.json'))
N=int(sys.argv[1]) if len(sys.argv)>1 else 4
for pid,L in R.items():
    for i,t in enumerate(L[:N]):
        fn=f'photos/full/{pid}-{i}.jpg'
        if os.path.exists(fn): continue
        orig=I[t]['thumb'].split('?')[0]
        for k in range(2):
            try:
                data=urllib.request.urlopen(urllib.request.Request(orig,headers=UA),timeout=120).read()
                im=Image.open(io.BytesIO(data)); 
                from PIL import ImageOps
                im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((1600,1600),Image.LANCZOS)
                im.save(fn,quality=84,optimize=True,progressive=True); break
            except Exception as e:
                print('err',pid,i,e,flush=True); time.sleep(15)
        time.sleep(3)
    print(pid,flush=True)
