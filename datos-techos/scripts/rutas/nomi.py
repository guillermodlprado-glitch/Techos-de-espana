import json,time,urllib.request,urllib.parse,math,os,sys
sys.path.insert(0,'.'); from spec import S
UA={"User-Agent":"rutas-montana-script/1.0"}
cache=json.load(open('cache/nomi.json')) if os.path.exists('cache/nomi.json') else {}
def hav(a,b,c,d):
    R=6371;p=math.radians
    return 2*R*math.asin(math.sqrt(math.sin(p(c-a)/2)**2+math.cos(p(a))*math.cos(p(c))*math.sin(p(d-b)/2)**2))
def look(q,la,lo,d=0.08):
    ck=f"{q}|{la:.2f}|{lo:.2f}"
    if ck not in cache:
        url="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode(dict(q=q,format='jsonv2',limit=6,viewbox=f"{lo-d},{la+d},{lo+d},{la-d}",bounded=1))
        try: cache[ck]=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30))
        except Exception as e: print('ERR',q,e); cache[ck]=None
        time.sleep(1.1)
    return cache[ck] or []
BAD={('waterway','stream'),('waterway','river'),('boundary','administrative'),('information','board')}
def best(res,la,lo):
    good=[r for r in res if (r['category'],r['type']) not in BAD and not r['category']=='highway']
    pool=good or []
    return pool[0] if pool else None
out={}
if __name__=='__main__':
  for k,s in S.items():
    for i,(n,la,lo,t,q) in enumerate(s['wps']):
        if not q or la is None: continue
        qs=[q] if isinstance(q,str) else q
        sel=None
        for qq in qs:
            res=look(qq,la,lo)
            sel=best(res,la,lo)
            if sel: break
        if sel:
            out[f"{k}|{i}"]=[float(sel['lat']),float(sel['lon']),sel['display_name'][:60],sel['category']+'/'+sel['type']]
            print(f"{k:26s}{n[:28]:30s} -> {sel['display_name'][:45]:47s}{sel['category']}/{sel['type']} {hav(la,lo,float(sel['lat']),float(sel['lon'])):.2f}km")
        else: print(f"{k:26s}{n[:28]:30s} -> NONE")
  json.dump(cache,open('cache/nomi.json','w'),ensure_ascii=False)
  json.dump(out,open('cache/wpfix.json','w'),ensure_ascii=False,indent=0)
