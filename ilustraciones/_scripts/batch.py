import sys, json, math, time, traceback, cairosvg
from render import *
P={p['id']:p for p in json.load(open('/mnt/project-files/web/data/picos.json'))}
OVR={ # id: (az viewer->summit, D m, height above ground, note)
 'penalara':(128,12000,30,'desde Segovia'),
 'teide':(15,7000,30,'desde Las Cañadas'),
 'mulhacen':(180,6000,150,'cara norte'),
 'veleta':(122,10000,100,'desde la Vega de Granada'),
 'aneto':(160,5000,150,'desde La Renclusa (norte)'),
 'monte-perdido':(45,7000,150,'desde Ordesa'),
 'vignemale':(180,5000,150,'cara norte, desde Gaube'),
 'moncayo':(225,15000,30,'desde el Somontano / Tarazona'),
 'magina':(90,6000,0,'desde el este (Bedmar)'),
 'almanzor':(180,5000,150,'cara norte, desde la Laguna Grande'),
}
DIRS=['N','NE','E','SE','S','SO','O','NO']
def card(b): return DIRS[int(((b+22.5)%360)//45)]
res={}
for pid in sys.argv[1:]:
    p=P[pid]; t=time.time()
    try:
        sc=Scene(p['lat'],p['lon'])
        if pid in OVR:
            az0,D0,_,note=OVR[pid]
            sco,(az,D,info)=best_view(sc,azs=[az0,az0-15,az0+15,az0-30,az0+30],Ds=[D0,D0*0.7,D0*1.4])
            if az!=az0: note+=f' (ajustado {az0}->{az})'
        else:
            sco,(az,D,info)=best_view(sc); note=''
            if info.get('relief',0)<2.5:
                sco2,(az2,D2,info2)=best_view(sc,Ds=[1200,2000,3000])
                if sco2>sco: az,D,info=az2,D2,info2
        hab=None
        paths,meta=render(sc,az,D)
        s=svg(paths)
        open(f'out/{pid}.svg','w').write(s)
        cairosvg.svg2png(bytestring=s.replace('currentColor','#222').encode(),write_to=f'out/{pid}.png',output_width=600,background_color='#f4f0e8')
        vlat,vlon,vh=meta['viewer']
        res[pid]=dict(azimut=az,distanciaM=D,vistaDesde=card((az+180)%360),
          nota=note,observador=[round(vlat,5),round(vlon,5),round(vh)],exageracionVertical=round(meta['E'],2),
          equidistanciaCurvasM=meta['step'],cimaDEM=round(float(sc.sh)))
        print(pid,az,D,hab,round(time.time()-t,1),flush=True)
    except Exception as e:
        traceback.print_exc(); print('FAIL',pid,flush=True)
json.dump(res,open(f'out/meta_{sys.argv[1]}.json','w'),ensure_ascii=False)
