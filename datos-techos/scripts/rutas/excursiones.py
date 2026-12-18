import json,sys
sys.path.insert(0,'.')
from spec import S
P={p['id']:p for p in json.load(open('/mnt/project-files/web/data/picos.json'))}
R=json.load(open('out/resumen.json'))
EXTRA={'el-torreon-caceres-0':['canchal-de-la-ceja'],'cabezas-de-hierro-0':['valdemartin'],'pena-prieta-sur-0':[]}
out=[]
for key in S:
    pid,i=key.rsplit('-',1);i=int(i);a=P[pid]['rutas'][i];r=R[key];rid=f'{pid}-{i+1}'
    titulo=f"{P[pid]['nombre']}: {a['nombre']}" if a.get('nombre') and a['nombre']!='Ascensión' else f"{P[pid]['nombre']}"
    out.append(dict(id=rid,titulo=titulo,fecha=a.get('fecha') or '',fechaISO=a.get('fechaISO'),
      tipo='esqui' if 'Esquí' in (a.get('fecha') or '') else 'cumbre',
      picos=[pid]+EXTRA.get(key,[]),rutaRef={'pico':pid,'indice':i},
      distanciaKm=r['distanciaKm'],desnivel=a.get('desnivel'),desnivelCalculado=r['desnivelCalculado'],
      tiempo=a.get('tiempo') or '',dificultad=a.get('dificultad') or '',exigencia=a.get('exigencia') or '',
      descripcion=a.get('descripcion') or '',track=f'rutas/{rid}.geojson',relieve=f'rutas/{rid}-relieve.geojson',gpx=f'rutas/{rid}.gpx',
      trackCalidad='aproximado' if r['confianza'] in ('alta','media') else 'esquematico',confianza=r['confianza'],
      motivosConfianza=r['motivosConfianza'],idaYVuelta=r['idaYVuelta'],nota=r['nota'],
      fuente='pdf',fotos=[],companeros=[]))
json.dump(out,open('out/excursiones.json','w'),ensure_ascii=False,indent=1)
from collections import Counter;print(len(out),Counter(o['confianza'] for o in out),Counter(o['tipo'] for o in out))
