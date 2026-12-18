import sys, json, re, csv, math, os
sys.path.insert(0,'/tmp/build')
from textlib import seg, entorno, PAGES

def F(fecha,desn,tiempo,dif,exig,pag):
    return dict(fecha=fecha,desnivel=desn,tiempo=tiempo,dificultad=dif,exigencia=exig,paginaFicha=pag)
def R(nombre,ficha,acceso="",descripcion="",perfil=None,nota=None):
    r=dict(nombre=nombre,acceso=acceso,descripcion=descripcion,**ficha,perfil=perfil or [])
    if nota: r["nota"]=nota
    return r
def P(*pts): return [dict(km=k,alt=a,punto=n) for k,a,n in pts]
FE='FECHA ASCENSIÓN'

S=[]
def add(**k): S.append(k)

# ---------- TECHOS AUTONÓMICOS ----------
add(id="penalara",nombre="Peñalara",altitud=2428,comunidad="Madrid",comunidades=["Madrid","Castilla y León"],provincias=["Madrid","Segovia"],
    sistema="Sierra de Guadarrama",techoDe=["Comunidad de Madrid","Madrid","Segovia"],tipo="autonomico",estado="hecho",paginas=[11,15],
    entorno=entorno(12),comentarioAutor=seg(14,'Debido a la','RUTA DESDE EL PUERTO',include_start=True),
    rutas=[R("Ruta desde el Puerto de Cotos",F("Varias",650,"5 horas","Fácil +","Media",14),descripcion=seg(14,'RUTA DESDE EL PUERTO DE COTOS:',FE),
             perfil=P((None,1800,"Puerto de Cotos"),(None,2428,"Peñalara"))),
           R("Ruta desde La Granja de San Ildefonso (Segovia)",F("Varias",1250,"8 horas","Media -","Media-Alta",15),descripcion=seg(15,'RUTA DESDE LA GRANJA DE SAN ILDEFONSO (SEGOVIA):',FE),
             perfil=P((0,1200,"La Granja"),(None,1880,"Choza Aranguez"),(None,2428,"Peñalara")))])
add(id="aneto",nombre="Aneto",altitud=3404,comunidad="Aragón",provincias=["Huesca"],sistema="Pirineos",techoDe=["Aragón","Huesca","Pirineos"],tipo="autonomico",estado="hecho",paginas=[18,22],
    entorno=entorno(19),
    rutas=[R("Ruta clásica por La Renclusa (norte)",F("Varias",None,None,None,None,None),acceso=seg(21,'ACCESO AL PUNTO DE INICIO:','RUTA CLÁSICA POR LA RENCLUSA:'),descripcion=seg(21,'RUTA CLÁSICA POR LA RENCLUSA:',None),
             perfil=P((None,1893,"La Besurta"),(None,2140,"Refugio La Renclusa"),(None,2900,"Portillón Superior"),(None,3201,"Collado de Coronas"),(None,3404,"Aneto")),
             nota="El PDF solo incluye una ficha (pág. 22) al final de las dos rutas; aquí se asigna a la ruta sur. Según el texto, la cumbre se alcanza a unas 5-6 horas desde La Renclusa."),
           R("Ruta sur por Coronas",F("Varias",1600,"12 horas","Media-Alta","Alta",22),acceso=seg(21,'ACCESO AL PUNTO DE INICIO:','RUTA CLÁSICA POR LA RENCLUSA:'),descripcion=seg(22,'RUTA SUR POR CORONAS:',FE),
             perfil=P((None,1950,"Puente de Coronas"),(None,3201,"Collado de Coronas"),(None,3404,"Aneto")))])
add(id="mulhacen",nombre="Mulhacén",altitud=3479,comunidad="Andalucía",provincias=["Granada"],sistema="Sierra Nevada",techoDe=["Andalucía","Granada","Península Ibérica"],tipo="autonomico",estado="hecho",paginas=[27,30],
    entorno=entorno(28),
    rutas=[R("Desde la Hoya del Portillo (Capileira) por el refugio Poqueira",F("26/10/2013",1700,"13 horas","Fácil","Alta",30),acceso=seg(30,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(30,'RUTA:',FE),
             perfil=P((0,2100,"Hoya del Portillo (Capileira)"),(9,2500,"Refugio Poqueira"),(None,3479,"Mulhacén")))])
add(id="pico-del-lobo",nombre="Pico del Lobo",altitud=2274,comunidad="Castilla-La Mancha",provincias=["Guadalajara"],sistema="Sierra de Ayllón",techoDe=["Castilla-La Mancha","Guadalajara"],tipo="autonomico",estado="hecho",paginas=[35,38],
    entorno=entorno(36),
    rutas=[R("Desde la estación de esquí de La Pinilla (Segovia)",F("18/07/2020",800,"5 horas","Fácil","Media",38),acceso=seg(38,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(38,'RUTA:',FE),
             perfil=P((0,1500,"Parking La Pinilla"),(1,1650,""),(2,1833,""),(3,2030,""),(4,2180,""),(5.1,2274,"Pico del Lobo")))])
add(id="pica-destats",nombre="Pica d'Estats",altitud=3143,comunidad="Cataluña",provincias=["Lleida"],sistema="Pirineos",techoDe=["Cataluña","Lleida"],tipo="autonomico",estado="hecho",paginas=[42,45],
    entorno=entorno(43),
    rutas=[R("Desde el Pla de Boet (Vall Ferrera) por los lagos de Sotllo y Estats",F("08/08/2020",1800,"12 horas","Media +","Alta",45),acceso=seg(45,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(45,'RUTA:',FE),
             perfil=P((0,1870,"Parking"),(None,1940,"Refugio de Vall Ferrera"),(None,2340,"Lago de Sotllo"),(None,2471,"Lago de Estats"),(None,2884,"Collado de Sotllo"),(None,3143,"Pica d'Estats")))])
add(id="mesa-de-los-tres-reyes",nombre="Mesa de los Tres Reyes",altitud=2446,comunidad="Navarra",comunidades=["Navarra","Aragón"],provincias=["Navarra","Huesca"],sistema="Pirineos",techoDe=["Navarra"],tipo="autonomico",estado="hecho",paginas=[47,50],
    entorno=entorno(48),
    rutas=[R("Desde el refugio de Linza (Ansó)",F("27/08/2020",1300,"7 horas","Media","Media-Alta",50),acceso=seg(50,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(50,'RUTA:',FE),
             perfil=P((0,1338,"Refugio de Linza"),(1,1480,""),(3,1800,""),(4,1920,""),(5,1856,""),(6,2000,""),(7,2100,""),(8,2300,""),(8.5,2446,"Mesa de los Tres Reyes")))])
add(id="pena-trevinca",nombre="Peña Trevinca",altitud=2127,comunidad="Galicia",comunidades=["Galicia","Castilla y León"],provincias=["Ourense","Zamora"],sistema="Macizo Galaico-Leonés",techoDe=["Galicia","Ourense","Zamora"],tipo="autonomico",estado="hecho",paginas=[51,54],
    entorno=entorno(52),
    rutas=[R("Desde la Laguna de los Peces (Sanabria)",F("19/09/2020",1050,"9:15 horas","Fácil","Media",54),acceso=seg(54,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(54,'RUTA:',FE),
             perfil=P((0,1700,"Parking Laguna de los Peces"),(1,1776,""),(2,1860,""),(3,1900,""),(4,1920,""),(5,1840,""),(6,1723,""),(7,1730,""),(8,1608,""),(9,1610,""),(10,1610,""),(11,1811,""),(12.3,2127,"Peña Trevinca")))])
add(id="el-torreon-caceres",nombre="El Torreón (Calvitero)",altitud=2400,comunidad="Extremadura",provincias=["Cáceres"],sistema="Sierra de Béjar",techoDe=["Extremadura","Cáceres"],tipo="autonomico",estado="hecho",paginas=[55,58],
    entorno=entorno(56),
    rutas=[R("Desde la plataforma del Travieso (Candelario) por el cordal del Calvitero",F("26/05/2021",980,"7:00 horas","Media +","Media +",58),acceso=seg(58,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(58,'RUTA:',FE),
             perfil=P((0,1850,"Plataforma del Travieso"),(1,2104,""),(2,2264,""),(3,2360,""),(None,2393,"El Calvitero"),(4,2350,""),(None,2428,"Canchal de la Ceja"),(6,2390,""),(None,None,"Paso del Diablo"),(7.5,2400,"El Torreón")))])
add(id="pico-del-obispo",nombre="Pico del Obispo",altitud=2014,comunidad="Región de Murcia",provincias=["Murcia"],sistema="Macizo de Revolcadores",techoDe=["Región de Murcia","Murcia"],tipo="autonomico",estado="hecho",paginas=[60,63],
    entorno=entorno(61),
    rutas=[R("Circular desde Inazares",F("6/11/2021",850,"5:30 horas","Fácil","Fácil-Media",63),acceso=seg(63,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(63,'RUTA:',FE),
             perfil=P((0,1330,"Inazares"),(1.3,1443,""),(2,1540,""),(3,1568,""),(4,1800,""),(5,1920,""),(6,1918,""),(6.6,2014,"Pico del Obispo")))])
add(id="aitxuri",nombre="Aketegui-Aitxuri",altitud=1551,comunidad="País Vasco",provincias=["Guipúzcoa"],sistema="Sierra de Aizkorri",techoDe=["País Vasco","Guipúzcoa"],tipo="autonomico",estado="hecho",paginas=[64,67],
    entorno=entorno(65),
    rutas=[R("Desde el Santuario de Arantzazu por las campas de Urbia",F("27/05/2022",920,"5:30 horas","Fácil","Media",67),acceso=seg(67,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(67,'RUTA:',FE),
             perfil=P((0,744,"Monasterio de Arantzazu"),(1,823,"Hayedo"),(2,906,""),(3,1011,""),(4,1118,"Ermita de Urbia"),(5,1112,"Campas de Urbia"),(6,1227,"Caseríos / bordas"),(7.2,1551,"Aketegui-Aitxuri")))])
add(id="san-lorenzo",nombre="San Lorenzo",altitud=2271,comunidad="La Rioja",provincias=["La Rioja"],sistema="Sierra de la Demanda",techoDe=["La Rioja","Sierra de la Demanda"],tipo="autonomico",estado="hecho",paginas=[69,72],
    entorno=entorno(70),
    rutas=[R("Circular desde la estación de esquí de Valdezcaray",F("15/10/2022",720,"3:12 horas","Fácil","Media",72),acceso=seg(72,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(72,'RUTA:',FE),
             perfil=P((0,1550,"Parking estación"),(None,1640,""),(None,1968,"Final telesilla Colocobia"),(3,2271,"San Lorenzo"),(None,2132,""),(None,1888,"Collado")))])
add(id="alto-de-las-barracas",nombre="Alto de las Barracas (Cerro Calderón)",altitud=1838,comunidad="Comunidad Valenciana",comunidades=["Comunidad Valenciana","Aragón"],provincias=["Valencia"],sistema="Sierra de Javalambre",techoDe=["Comunidad Valenciana","Valencia"],tipo="autonomico",estado="hecho",paginas=[73,76],
    entorno=entorno(74),
    rutas=[R("Desde la pista de la Puebla de San Miguel (Rincón de Ademuz)",F("29/10/2022",250,"2:30 horas","Muy Fácil","Fácil",76),acceso=seg(76,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(76,'RUTA:',FE),
             perfil=P((0,1600,"Punto de inicio"),(None,1838,"Alto de las Barracas / Cerro Calderón")))])
add(id="pena-vieja",nombre="Peña Vieja",altitud=2614,comunidad="Cantabria",provincias=["Cantabria"],sistema="Picos de Europa",techoDe=["Cantabria"],tipo="autonomico",estado="hecho",paginas=[77,80],
    entorno=entorno(78),
    rutas=[R("Desde el teleférico de Fuente Dé por La Canalona",F("Varias",880,"4:50 horas","Media +","Media +",80),acceso=seg(80,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(80,'RUTA:',FE),
             perfil=P((0,1840,"El Cable (teleférico)"),(None,1913,"Desvío al refugio de Áliva"),(4,2230,"Desvío a La Canalona"),(None,2452,"Collado de la Canalona"),(None,2614,"Peña Vieja")))])
add(id="torrecerredo",nombre="Torrecerredo",altitud=2650,comunidad="Asturias",comunidades=["Asturias","Castilla y León"],provincias=["Asturias","León"],sistema="Picos de Europa",techoDe=["Asturias","Castilla y León","León","Picos de Europa","Cordillera Cantábrica"],tipo="autonomico",estado="hecho",paginas=[81,86],
    entorno=entorno(82),
    rutas=[R("Desde Sotres-Pandébano por el refugio de Urriellu",F("13-14/09/2023",1800,"12:30 horas","Media-Alta","Alta",85),acceso=seg(84,'ACCESO AL PUNTO DE INICIO:',None),descripcion=seg(85,'RUTA:',FE),
             perfil=P((None,1950,"Refugio de Urriellu"),(None,None,"Brecha de los Cazadores"),(None,2273,"Horcada Arenera"),(None,2650,"Torrecerredo")))])
add(id="teide",nombre="Teide",altitud=3715,comunidad="Canarias",provincias=["Santa Cruz de Tenerife"],isla="Tenerife",sistema="Volcán del Teide",techoDe=["Canarias","Santa Cruz de Tenerife","España"],tipo="autonomico",estado="hecho",paginas=[93,96],
    entorno=entorno(94),
    rutas=[R("Desde Montaña Blanca por el refugio de Altavista",F("5-6/10/2026",1400,"10 horas","Media","Alta",96),acceso=seg(96,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(96,'RUTA:',FE),
             perfil=P((0,2350,"Parking Montaña Blanca"),(None,3260,"Refugio de Altavista"),(None,3715,"Teide")))])
add(id="puig-major",nombre="Puig Major",altitud=1436,comunidad="Islas Baleares",provincias=["Islas Baleares"],isla="Mallorca",sistema="Sierra de Tramuntana",techoDe=["Islas Baleares","Mallorca"],tipo="autonomico",estado="hecho",paginas=[99,102],
    entorno=entorno(100),
    rutas=[R("Desde la carretera Ma-10 por las casas de nieve y la pista militar",F("12/11/2026",600,"3 horas","Media - Baja","Media",102),acceso=seg(102,'ACCESO AL PUNTO DE INICIO:','RUTA:'),descripcion=seg(102,'RUTA:',FE),
             perfil=P((0,818,"Aparcamiento Ma-10"),(None,1200,"Collado / valla militar"),(None,1436,"Puig Major")),
             nota="El texto sitúa el aparcamiento en el km 37,700 de la Ma-10; el croquis (pág. 101) pone PK 87,700.")])

# ---------- TECHOS PROVINCIALES HECHOS ----------
def short(id,nombre,alt,com,provs,sis,techo,pag,start,ficha,tipo="provincial",estado="hecho",rutaNombre="Ascensión",**kw):
    add(id=id,nombre=nombre,altitud=alt,comunidad=com,provincias=provs,sistema=sis,techoDe=techo,tipo=tipo,estado=estado,paginas=[pag],
        resumen=seg(pag,start,FE),rutas=[R(rutaNombre,F(*ficha,pag))],**kw)
short("el-chullo","El Chullo",2612,"Andalucía",["Almería","Granada"],"Sierra Nevada",["Almería"],34,"EL CHULLO (2.612 m)",("18/05/2026",600,"4 horas","Fácil +","Media +"))
short("el-torreon-cadiz","El Torreón",1654,"Andalucía",["Cádiz"],"Sierra de Grazalema",["Cádiz"],33,"EL TORREÓN (1.654 m)",("15/11/2024",800,"4 horas","Fácil +","Media +"))
short("cumbre-de-los-bonales","Cumbre de los Bonales",1053,"Andalucía",["Huelva"],"Sierra Morena",["Huelva"],31,"BONALES (1.055 m)",("10/07/2022",500,"4 horas","Fácil","Fácil"))
short("moncayo","Moncayo",2314,"Aragón",["Zaragoza","Soria"],"Sistema Ibérico",["Zaragoza","Soria","Sistema Ibérico"],26,"MONCAYO (2.314 m)",("26/10/2022",750,"5 horas","Fácil","Media"),comunidades=["Aragón","Castilla y León"])
add(id="pico-de-las-nieves",nombre="Pico de las Nieves",altitud=1949,comunidad="Canarias",provincias=["Las Palmas"],isla="Gran Canaria",sistema="Centro de la isla",techoDe=["Las Palmas","Gran Canaria"],tipo="provincial",estado="hecho",paginas=[97],
    resumen=seg(97,'EL PICO DE LAS NIEVES (1.949 m)','La ruta elegida'),
    rutas=[R("Desde Llanos de la Pez",F("6/10/2026",300,"2 horas","Fácil","Fácil",97),descripcion=seg(97,'La ruta elegida',FE,include_start=True))])
short("las-cabras","Las Cabras",2083,"Castilla-La Mancha",["Albacete"],"Sierra de las Cabras",["Albacete"],39,"LAS CABRAS (2.083 m)",("26/12/2021",600,"4 horas","Fácil +","Media"))
short("pico-del-amor","Pico del Amor",1379,"Castilla-La Mancha",["Ciudad Real","Toledo"],"Montes de Toledo",["Ciudad Real"],41,"PICO DEL AMOR (1.379 m)",("27/11/2022",500,"5 horas","Fácil","Media"))
short("cerro-mogorrita","Cerro Mogorrita",1864,"Castilla-La Mancha",["Cuenca"],"Serranía de Cuenca",["Cuenca"],41,"CERRO MOGORITA (1.864 m)",("31/10/2022",300,"2 horas","Fácil","Fácil"))
short("rocigalgo","Rocigalgo",1449,"Castilla-La Mancha",["Toledo","Ciudad Real"],"Montes de Toledo",["Toledo"],40,"ROCIGALGO (1.449 m)",("18/09/2021",850,"7 horas","Fácil +","Media +"))
short("almanzor","Almanzor",2591,"Castilla y León",["Ávila"],"Sierra de Gredos",["Ávila","Sierra de Gredos","Sistema Central"],91,"ALMANZOR (2.591 m)",("15/09/2024",1400,"14 horas","Media-Alta","Alta"))
short("san-millan","San Millán",2131,"Castilla y León",["Burgos"],"Sierra de la Demanda",["Burgos"],92,"SAN MILLÁN (2.131 m)",("2/07/2026",1300,"8 horas","Media","Media - Alta"),rutaNombre="Desde el Área Recreativa de Zarcia por la ruta de las cascadas")
short("pena-prieta-sur","Peña Prieta Sur",2537,"Castilla y León",["Palencia"],"Macizo de Fuentes Carrionas",["Palencia"],90,"PEÑA PRIETA SUR (2.537 m)",("24/07/2024",1300,"7 horas","Media","Media-Alta"))
short("canchal-de-la-ceja","Canchal de la Ceja",2428,"Castilla y León",["Salamanca"],"Sierra de Béjar",["Salamanca"],87,"EL CANCHAL DE LA CEJA (2.428 m)",("26/05/2021",600,"5 horas","Fácil","Media"))
short("cuchillejo","El Cuchillejo",933,"Castilla y León",["Valladolid"],"Meseta Norte",["Valladolid"],89,"EL CUCHILLEJO (933) m)",("25/11/2021",200,"2 horas","Fácil","Fácil"))
short("tentudia","Cerro de Tentudía",1112,"Extremadura",["Badajoz"],"Sierra Morena",["Badajoz"],59,"CERRO DE TENTUDÍA (1.181 m)",("10/07/2022",30,"0 horas","Ninguna","Ninguna"))
short("gorbea","Gorbea",1482,"País Vasco",["Álava","Vizcaya"],"Macizo de Gorbea",["Álava","Vizcaya"],68,"GORBEA (1.481 m)",("12/05/2023",800,"6 horas","Fácil","Media"))

# ---------- TECHOS PROVINCIALES PENDIENTES (solo en el listado) ----------
def pend(id,nombre,alt,com,prov,sis,pag):
    add(id=id,nombre=nombre,altitud=alt,comunidad=com,provincias=[prov],sistema=sis,techoDe=[prov],tipo="provincial",estado="pendiente",paginas=[pag],resumen="",rutas=[])
pend("la-tinosa","La Tiñosa",1568,"Andalucía","Córdoba","Sistema Subbético",7)
pend("magina","Mágina",2164,"Andalucía","Jaén","Sistema Subbético",7)
pend("la-maroma","La Maroma",2069,"Andalucía","Málaga","Sierra de Tejeda",7)
pend("terril","Terril",1128,"Andalucía","Sevilla","Sierra del Tablón",7)
pend("penarroya","Peñarroya / Javalambre",2028,"Aragón","Teruel","Sierra de Javalambre",7)
pend("costa-cabirolera","Pic de Costa Cabriolera",2604,"Cataluña","Barcelona","Sierra del Cadí",8)
pend("puigmal","Puigmal",2910,"Cataluña","Girona","Pirineos",8)
pend("caro","Caro",1442,"Cataluña","Tarragona","Sierra Els Ports (Maestrazgo)",8)
pend("pilar","Pilar",803,"Galicia","A Coruña","Montes de Bocelo",8)
pend("mustallar","El Mustallar",1934,"Galicia","Lugo","Sierra de los Ancares",8)
pend("faro","Faro",1181,"Galicia","Pontevedra","Sierra de Faro",8)
pend("aitana","Aitana",1557,"Comunidad Valenciana","Alicante","Sierra de Aitana",8)
pend("penagolosa","Peñagolosa",1815,"Comunidad Valenciana","Castellón","Macizo de Peñagolosa",8)

# ---------- OTRAS CUMBRES EMBLEMÁTICAS ----------
def emb(id,nombre,alt,com,provs,sis,pag,start,ficha,include_start=False,end=FE,**kw):
    add(id=id,nombre=nombre,altitud=alt,comunidad=com,provincias=provs,sistema=sis,techoDe=kw.pop("techoDe",[]),tipo="emblematico",estado="hecho",paginas=[pag],
        resumen=seg(pag,start,end,include_start=include_start),rutas=[R(kw.pop("rutaNombre","Ascensión"),F(*ficha,pag))],**kw)
emb("la-maliciosa","La Maliciosa",2227,"Madrid",["Madrid"],"Sierra de Guadarrama",16,"LA MALICIOSA 2.227 m",("Varias",800,"5-6 horas","Fácil","Media"))
emb("cabezas-de-hierro","Cabezas de Hierro",2381,"Madrid",["Madrid"],"Sierra de Guadarrama",17,"CABEZAS DE HIERRO (2.381 m)",("Varias",600,"6 horas","Fácil","Media"),techoDe=["Cuerda Larga"])
emb("valdemartin","Valdemartín",2280,"Madrid",["Madrid"],"Sierra de Guadarrama",17,"VALDEMARTIN (2.280 m)",("Varias",600,"6 horas","Fácil","Media"))
emb("posets","Posets",3369,"Aragón",["Huesca"],"Pirineos",24,"Es la segunda",("Varias",1800,"14 horas","Media","Alta"),include_start=True)
emb("monte-perdido","Monte Perdido",3348,"Aragón",["Huesca"],"Pirineos",24,"MONTE PERDIDO (3.348 m)",("Varias",2000,"15 horas","Media-Alta","Alta"))
emb("vignemale","Vignemale",3299,"Aragón",["Huesca"],"Pirineos",25,"Se encuentra en la divisoria",("12/08/2013",1800,"14 horas","Media-Alta","Alta"),include_start=True,techoDe=["Pirineo francés"])
emb("veleta","Veleta",3394,"Andalucía",["Granada"],"Sierra Nevada",32,"VELETA (3.394 m)",("30/04/2022 (Esquí de Montaña)",1100,"5 horas","Media -","Alta"))
emb("el-ocejon","El Ocejón",2046,"Castilla-La Mancha",["Guadalajara"],"Sistema Central",40,"EL OCEJÓN (2.046 m)",("Varias",800,"6 horas","Fácil +","Media +"))
emb("montarto","Montarto",2833,"Cataluña",["Lleida"],"Pirineos",46,"MONTARTO (2.833 m)",("15/06/2013",1500,"10 horas","Media","Alta"),techoDe=["Valle de Arán"])
emb("el-teleno","El Teleno",2188,"Castilla y León",["León"],"Montes de León",89,"Emblemática y sagrada",("26/10/2018",1100,"6 horas","Fácil +","Media-Alta"),include_start=True,techoDe=["Montes de León"])
emb("roque-de-los-muchachos","Roque de los Muchachos",2428,"Canarias",["Santa Cruz de Tenerife"],"Caldera de Taburiente",98,"EL ROQUE DE LOS MUCHACHOS (2.428 m)",("5/12/2023",300,"2 horas","Fácil","Fácil"),end="La Ruta elegida",isla="La Palma",techoDe=["La Palma"],rutaNombre="Desde el Morro de la Cebolla por el GR131")
S[-1]["rutas"][0]["descripcion"]=seg(98,'La Ruta elegida',FE,include_start=True)

json.dump(S,open('/tmp/build/stage1.json','w'),ensure_ascii=False,indent=1)
print(len(S), sum(len(s["rutas"]) for s in S))
