import json, re, unicodedata, sys, os, time, urllib.request
from PIL import Image, ImageDraw
UA={'User-Agent':'PeakIllustrations/1.0 (generic research client)'}
C=json.load(open('photos/candidates.json')); I=json.load(open('photos/info.json'))
P={p['id']:p for p in json.load(open('/mnt/project-files/web/data/picos.json'))}
OKLIC=re.compile(r'^(cc[- ]by|cc0|public domain|pd)',re.I)
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
rank={}
for pid,c in C.items():
    name=norm(P[pid]['nombre'].split(' (')[0].split(' /')[0]).replace('pico ','').replace('el ','').replace('la ','')
    toks=[t for t in re.split(r'[^a-z]+',name) if len(t)>3]
    L=[]
    for t in c['files']:
        x=I.get(t)
        if not x or not x.get('w') or x.get('mime')!='image/jpeg': continue
        if not OKLIC.search(x['licencia'] or ''): continue
        if x['w']<1200 or x['h']<700: continue
        ar=x['w']/x['h']
        s=0
        if any(k in norm(t) for k in toks): s+=3
        if t[5:] in c['p18']: s+=4
        if 'Quality images' in x['cats']: s+=3
        if 'Featured pictures' in x['cats'] or 'Valued images' in x['cats']: s+=3
        if 1.2<=ar<=2.3: s+=2
        elif ar<1: s-=1
        if x['w']>=2400: s+=1
        L.append((s,t))
    L.sort(reverse=True)
    rank[pid]=[t for s,t in L[:8]]
json.dump(rank,open('photos/rank.json','w'),ensure_ascii=False,indent=1)
print({k:len(v) for k,v in rank.items()})
