import json, re, sys, time, os, urllib.request, urllib.parse, io
from PIL import Image
sys.path.insert(0,'.')
from photos_api import api
C=json.load(open('photos/candidates.json'))
P={p['id']:p for p in json.load(open('/mnt/project-files/web/data/picos.json'))}
BAD=re.compile(r'map|mapa|plano|sign|señal|senal|cartel|panel|logo|escudo|flag|bandera|\.svg|\.pdf|\.tif|\.ogg|\.webm|diagram|route|ruta|track|perfil|profile|vertice|vértice|geodes|plaque|placa|buzon|buzón|refugio|hut|interior|iglesia|church|ermita|hermitage|stamp|sello|selfie',re.I)
OKLIC=re.compile(r'^(cc[- ]by|cc0|public domain|pd)',re.I)
info=json.load(open('photos/info.json')) if os.path.exists('photos/info.json') else {}
for pid,c in C.items():
    titles=[t for t in c['files'] if not BAD.search(t) and t not in info]
    for i in range(0,len(titles),40):
        r=api({'action':'query','prop':'imageinfo','titles':'|'.join(titles[i:i+40]),'iiprop':'url|size|mime|extmetadata','iiurlwidth':'1600'})
        for pg in r.get('query',{}).get('pages',[]):
            ii=(pg.get('imageinfo') or [{}])[0]
            em=ii.get('extmetadata',{})
            g=lambda k: re.sub('<[^>]+>','',em.get(k,{}).get('value','')).strip()
            info[pg['title']]=dict(w=ii.get('width'),h=ii.get('height'),mime=ii.get('mime'),thumb=ii.get('thumburl'),page=ii.get('descriptionurl'),
                autor=g('Artist'),licencia=g('LicenseShortName'),licurl=g('LicenseUrl'),cats=g('Categories'),fecha=g('DateTimeOriginal'))
    json.dump(info,open('photos/info.json','w'),ensure_ascii=False)
    print(pid,len(titles),flush=True)
