import json, re, urllib.request, urllib.error, urllib.parse, time, sys
UA={'User-Agent':'PeakIllustrations/1.0 (generic research client)'}
def apis(params, key, tries=4):
    for i in range(tries):
        r=api(params)
        if 'query' in r: return r['query'][key]
        time.sleep(8*(i+1))
    return []
def api(params, host='commons.wikimedia.org'):
    params={**params,'format':'json','formatversion':'2'}
    u=f'https://{host}/w/api.php?'+urllib.parse.urlencode(params)
    for i in range(6):
        time.sleep(1.5)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except urllib.error.HTTPError as e:
            err=e; ra=e.headers.get('Retry-After'); time.sleep(int(ra) if ra and ra.isdigit() else 10*(i+1))
        except Exception as e: time.sleep(5); err=e
    raise err
P=json.load(open('/mnt/project-files/web/data/picos.json'))
import os
out=json.load(open('photos/candidates.json')) if os.path.exists('photos/candidates.json') else {}
WD=json.load(open('photos/wd.json'))
for p in P:
    if p['id'] in out: continue
    w=WD.get(p['id'],{}); qid=w.get('qid'); cat=w.get('cat'); p18=w.get('p18',[])
    if not cat:
        hits=[h['title'][9:] for h in apis({'action':'query','list':'search','srsearch':p['nombre'],'srnamespace':'14','srlimit':'3'},'search')]
        cat=hits[0] if hits and p['nombre'].split(' (')[0].split(' /')[0].lower() in hits[0].lower() else None
    files=set('File:'+x for x in p18)
    if cat:
        files|={m['title'] for m in apis({'action':'query','list':'categorymembers','cmtitle':'Category:'+cat,'cmtype':'file','cmlimit':'100'},'categorymembers')}
    files|={m['title'] for m in apis({'action':'query','list':'geosearch','gscoord':f"{p['lat']}|{p['lon']}",'gsradius':'2500','gsnamespace':'6','gslimit':'60'},'geosearch')}
    out[p['id']]=dict(qid=qid,cat=cat,p18=p18,files=sorted(files))
    print(p['id'],qid,cat,len(files),flush=True)
    json.dump(out,open('photos/candidates.json','w'),ensure_ascii=False,indent=1)
json.dump(out,open('photos/candidates.json','w'),ensure_ascii=False,indent=1)
