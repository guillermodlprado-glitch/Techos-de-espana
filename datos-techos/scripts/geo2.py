import json, time, urllib.request, urllib.parse
UA={"User-Agent":"TechosDataset/1.0 (personal project)"}
# name, viewbox lon1,lat1,lon2,lat2
Q={
"pico-del-lobo":[("Pico del Lobo",(-3.6,41.3,-3.3,41.1)),("Lobo",(-3.6,41.3,-3.3,41.1))],
"pico-del-obispo":[("Obispo",(-2.4,38.15,-2.15,38.0)),("Pico del Obispo",(-2.4,38.15,-2.15,38.0))],
"puig-major":[("Puig Major",(2.7,39.85,2.85,39.78)),("Puig Major de Son Torrella",(2.7,39.85,2.85,39.78))],
"cumbre-de-los-bonales":[("Bonales",(-6.6,38.1,-6.2,37.9)),("Cumbre",(-6.6,38.1,-6.2,37.9))],
"moncayo":[("San Miguel",(-1.9,41.85,-1.75,41.75)),("Moncayo",(-1.9,41.85,-1.75,41.75))],
"pico-de-las-nieves":[("Pico de las Nieves",(-15.65,28.0,-15.5,27.9)),("Morro de la Agujereada",(-15.65,28.0,-15.5,27.9))],
"pico-del-amor":[("Amor",(-4.2,39.6,-3.9,39.45))],
"gorbea":[("Gorbea",(-2.85,43.08,-2.7,42.98)),("Gorbeia",(-2.85,43.08,-2.7,42.98))],
"costa-cabirolera":[("Cabirolera",(1.5,42.35,1.8,42.25)),("Costa Cabirolera",(1.5,42.35,1.8,42.2))],
"caro":[("Caro",(0.25,40.85,0.4,40.75)),("Mont Caro",(0.25,40.85,0.4,40.75))],
"valdemartin":[("Valdemartín",(-4.0,40.85,-3.85,40.75))],
"faro":[("Faro",(-8.1,42.7,-7.8,42.5))],
"pena-prieta-sur":[("Peña Prieta",(-4.8,43.05,-4.65,42.98)),("Infierno",(-4.8,43.05,-4.65,42.98))],
"aitxuri":[("Aitxuri",(-2.4,43.0,-2.25,42.9)),("Aizkorri",(-2.4,43.0,-2.25,42.9))],
"mesa-de-los-tres-reyes":[("Mesa de los Tres Reyes",(-0.8,42.95,-0.65,42.88))],
}
for k,qs in Q.items():
    out=[]
    for q,vb in qs:
        url="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode({"q":q,"format":"json","limit":8,"extratags":1,"viewbox":",".join(map(str,vb)),"bounded":1})
        r=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30)); time.sleep(1.1)
        for x in r: out.append(f'{x.get("name")} [{x["class"]}/{x["type"]}] {float(x["lat"]):.5f},{float(x["lon"]):.5f} ele={(x.get("extratags") or {}).get("ele")} {x["osm_type"]}/{x["osm_id"]}')
    print(k,"|"," ; ".join(dict.fromkeys(out)) or "NADA")
