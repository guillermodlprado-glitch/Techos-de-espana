import json, re, csv, math, os, sys
sys.path.insert(0,'/tmp/build')
from coords import C
from textlib import seg, PAGES
S=json.load(open('/tmp/build/stage1.json'))
WD={r["qid"]:r for r in json.load(open('/tmp/build/wd2.json'))}
def dist(a,b,c,d):
    p=math.radians; return 2*6371*math.asin(math.sqrt(math.sin(p(c-a)/2)**2+math.cos(p(a))*math.cos(p(c))*math.sin(p(d-b)/2)**2))
N={
"pica-destats":"Altitud: el listado y el croquis dicen 3.152 m; la ficha de entorno y el mapa general dicen 3.143 m (cota oficial IGN). Se usa 3.143.",
"moncayo":"Altitud: en el listado (fila de Soria) aparece 2.164 m, errata; la ficha y la fila de Zaragoza dicen 2.314 m.",
"cumbre-de-los-bonales":"Altitud: el listado dice 1.053 m y la ficha 1.055 m. Se usa 1.053.",
"pico-de-las-nieves":"El listado pone como techo de Las Palmas el 'Morrón de la Agujereada 1.960 m'; la ficha describe el Pico de las Nieves (1.949 m) y dice que, junto al Morro, se considera el techo insular.",
"pico-del-amor":"El listado lo llama 'Pico del Amor Oeste' con 1.375 m; la ficha dice 1.379 m. Se usa 1.379.",
"tentudia":"Altitud: el listado dice 1.112 m (coincide con IGN) y la ficha 1.181 m. Se usa 1.112.",
"gorbea":"Altitud: el listado dice 1.482 m y la ficha 1.481 m. Se usa 1.482.",
"canchal-de-la-ceja":"La ficha dice 2.428 m; en la ruta del Torreón el texto dice 2.425 m (IGN: 2.427).",
"roque-de-los-muchachos":"La ficha dice 2.428 m; OpenStreetMap y Wikidata dan 2.426 m.",
"alto-de-las-barracas":"El mapa general lo llama 'Cerro Calderón'; el texto aclara que son el mismo pico.",
"el-torreon-caceres":"El final de la ruta dice 'Calvitero/Torreón (2401 metros)'; el resto del documento dice 2.400 m.",
"aitxuri":"El listado lo llama 'Aitxuri-Aketegui' y la ficha 'Aketegui-Aitxuri'. El texto explica que el vértice es Aketegui y Aitxuri está 1 m más alto.",
"penalara":"También es techo de Segovia (aparece en el listado de Castilla y León); aquí está como una sola entrada.",
"torrecerredo":"También es techo de Castilla y León y de León; el listado lo escribe 'Torrecerredo' y el mapa general 'Torre Cerredo'. Una sola entrada.",
"pena-trevinca":"También es techo de Zamora (Castilla y León). Una sola entrada.",
"moncayo_2":"",
"penarroya":"El listado dice 'Peñarroya/Javalambre', Sierra de Javalambre, 2.028 m. Peñarroya (2.028 m) está en la Sierra de Gúdar; Javalambre (2.019 m) es otra cumbre. Hay que confirmar con el autor cuál es.",
"costa-cabirolera":"El PDF escribe 'Costa Cabriolera'; el nombre habitual es 'Costa Cabirolera'.",
"cuchillejo":"Título con errata en el PDF: 'EL CUCHILLEJO (933) m)'.",
"cerro-mogorrita":"El título de la ficha lo escribe 'CERRO MOGORITA'.",
"pilar":"Listado: 'Pilar', 803 m, Montes de Bocelo. Ver nota de coordenadas.",
"mulhacen":"El acceso sitúa la barrera de la Hoya del Portillo a 2.150 m; el croquis dice 2.100 m.",
"puig-major":"Ver nota de la ruta sobre el km de la Ma-10.",
"aneto":"Solo hay una ficha (pág. 22) para las dos rutas descritas.",
}
def iso(f):
    m=re.match(r'(\d{1,2})(?:-\d{1,2})?/(\d{1,2})/(\d{4})',f or '')
    return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}" if m else None
def horas(t):
    if not t: return None
    m=re.match(r'(\d+):(\d+)',t)
    if m: return round(int(m[1])+int(m[2])/60,2)
    m=re.match(r'(\d+)-(\d+)',t)
    if m: return (int(m[1])+int(m[2]))/2
    m=re.match(r'(\d+)',t); return int(m[1]) if m else None
out=[]
for s in S:
    la,lo,osm,oele,qid,com=C[s["id"]]
    ver={"fuente":[],"distanciaWikidataKm":None}
    if osm: ver["fuente"].append(f"OpenStreetMap {osm} (ele={oele}) https://www.openstreetmap.org/{osm}")
    if qid:
        ver["fuente"].append(f"Wikidata {qid} https://www.wikidata.org/wiki/{qid}")
        w=WD.get(qid)
        if w: ver["distanciaWikidataKm"]=round(dist(la,lo,w["lat"],w["lon"]),2); ver["wikidataEle"]=w["ele"]
        if w and w["desc"].startswith("vértice geodésico"): ver["fuente"][-1]+=" (vértice geodésico IGN)"
    ver["comentario"]=com
    ok = (osm and qid and ver["distanciaWikidataKm"] is not None and ver["distanciaWikidataKm"]<=0.5)
    ver["estado"]="verificada (OSM y Wikidata coinciden)" if ok else "una sola fuente o discrepancia: revisar"
    rutas=[]
    for r in s["rutas"]:
        r=dict(r); r["fechaISO"]=iso(r["fecha"]); r["tiempoHoras"]=horas(r["tiempo"]); rutas.append(r)
    o=dict(id=s["id"],nombre=s["nombre"],altitud=s["altitud"],comunidad=s["comunidad"],comunidades=s.get("comunidades",[s["comunidad"]]),
           provincias=s["provincias"],isla=s.get("isla"),sistema=s["sistema"],techoDe=s["techoDe"],tipo=s["tipo"],estado=s["estado"],
           lat=round(la,4),lon=round(lo,4),coordenadas=ver,resumen=s.get("resumen",""),comentarioAutor=s.get("comentarioAutor",""),
           entorno=s.get("entorno"),rutas=rutas,compartidoCon=None,paginasPDF=s["paginas"],notasRevision=[n for n in [N.get(s["id"])] if n])
    if o["isla"] is None: del o["isla"]
    out.append(o)
# sanity
for o in out:
    for k,v in (o["entorno"] or {}).items(): assert len(v)>40,(o["id"],k)
    for r in o["rutas"]:
        if o["tipo"]=="autonomico": assert len(r["descripcion"])>200,(o["id"],r["nombre"])
    if o["tipo"]!="autonomico" and o["estado"]=="hecho": assert len(o["resumen"])>50,o["id"]
    # texts must not leak ficha labels
    blob=json.dumps(o,ensure_ascii=False)
    for bad in ["DESNIVEL +","EXIGENCIA FÍSICA:","Ficha de la Ascensión"]: assert bad not in blob,(o["id"],bad)
for d in ["/mnt/project-files/web/data","/mnt/project-files/datos-techos"]: os.makedirs(d,exist_ok=True)
json.dump(out,open("/mnt/project-files/web/data/picos.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(out,open("/mnt/project-files/datos-techos/picos.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
with open("/mnt/project-files/datos-techos/cumbres.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","nombre","altitud_m","comunidad","comunidades","provincias","sistema","techo_de","tipo","estado","lat","lon","coord_estado","coord_fuentes","emplazamiento","geologia","vegetacion","poblaciones","cultura","gastronomia","resumen","notas_revision","paginas_pdf"])
    for o in out:
        e=o["entorno"] or {}
        w.writerow([o["id"],o["nombre"],o["altitud"],o["comunidad"],"; ".join(o["comunidades"]),"; ".join(o["provincias"]),o["sistema"],"; ".join(o["techoDe"]),o["tipo"],o["estado"],o["lat"],o["lon"],o["coordenadas"]["estado"]," | ".join(o["coordenadas"]["fuente"]),e.get("emplazamiento",""),e.get("geologia",""),e.get("vegetacion",""),e.get("poblaciones",""),e.get("cultura",""),e.get("gastronomia",""),o["resumen"]," | ".join(o["notasRevision"]),"-".join(map(str,o["paginasPDF"]))])
with open("/mnt/project-files/datos-techos/ascensiones.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["cumbre_id","cumbre","ruta","fecha","fecha_iso","desnivel_m","tiempo","tiempo_horas","dificultad_tecnica","exigencia_fisica","acceso","descripcion","perfil","nota","pagina_pdf"])
    for o in out:
        for r in o["rutas"]:
            w.writerow([o["id"],o["nombre"],r["nombre"],r["fecha"],r["fechaISO"],r["desnivel"],r["tiempo"],r["tiempoHoras"],r["dificultad"],r["exigencia"],r["acceso"],r["descripcion"],json.dumps(r["perfil"],ensure_ascii=False),r.get("nota",""),r["paginaFicha"]])
# reto (textos generales)
comp=["Myriam","Jorge","Guillermo","María","Javier","Patti","Carlos","Paco V.","Manolo","Sonsoles E.","Miguel","Germán","Juan","Carlos Javier","Ángel Luís","Cristóbal","Paco B.","Nicky","Alberto","Mercedes","Isa","Iñigo","Irene","Iván","Pedro","Puri","Mamen","Piti","Sonsoles M.G.","Susana","Arturo","Josep","Juanrra","Miguel Ángel","José Antonio","Juan Carlos","José Mª","Carlos","Jesús","Ángela"]
reto=dict(titulo="Ascensión a los Techos de España por Comunidades Autónomas",subtitulo="Un viaje por las cumbres de España",autor="Agustín del Prado",edicion="Actualización 2026",lema="El esfuerzo te lleva, la diversión te mantiene",
  antecedentes=seg(3,'ANTECEDENTES',None),sinopsis=seg(4,'SINOPSIS DEL RETO','El objetivo'),
  pilares=[dict(titulo="El objetivo",texto="Coronar los picos más altos de cada comunidad autónoma, sumando además los más emblemáticos y los techos provinciales."),dict(titulo="El espíritu",texto="Ante todo, disfrute y diversión: preparación, marcha y esfuerzo compartido con amigos y quienes quieran acompañar."),dict(titulo="El descubrimiento",texto="Redescubrir la geografía rural de España: parajes, comarcas y rincones de gran belleza y poco frecuentados. Su cultura y su gastronomía.")],
  cifras=dict(techosAutonomicos=17,techosProvinciales=37,desnivelAcumulado="+41.800 m",distancia="≈500 km"),
  sistemasMontanosos=seg(5,'LOS SISTEMAS MONTAÑOSOS EN ESPAÑA',None),cierre=seg(105,'Objetivo Techos Autonómicos: CUMPLIDO','Un viaje',include_start=True),contraportada=seg(106,'POR COMUNIDADES AUTÓNOMAS','Agustín del Prado'),
  companeros=comp,companerosNota="El PDF solo trae una lista general de compañeros; no indica quién fue a cada ascensión.")
json.dump(reto,open("/mnt/project-files/web/data/reto.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(reto,open("/mnt/project-files/datos-techos/reto.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(out),sum(len(o["rutas"]) for o in out)); print(comp)
from collections import Counter
print(Counter((o["tipo"],o["estado"]) for o in out))
for o in out:
    c=o["coordenadas"]
    if not c["estado"].startswith("verificada"): print("REVISAR",o["id"],c["distanciaWikidataKm"],c["comentario"][:60])
