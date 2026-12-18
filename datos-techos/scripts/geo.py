import json, time, urllib.request, urllib.parse, sys
UA={"User-Agent":"TechosDataset/1.0 (personal project)"}
Q = {
"penalara":["Peñalara, Segovia"],
"aneto":["Aneto, Huesca"],
"mulhacen":["Mulhacén, Granada"],
"pico-del-lobo":["Pico del Lobo, Guadalajara","Pico del Lobo, Riaza"],
"pica-destats":["Pica d'Estats"],
"mesa-de-los-tres-reyes":["Mesa de los Tres Reyes"],
"pena-trevinca":["Peña Trevinca","Pena Trevinca"],
"el-torreon-caceres":["El Torreón, Cáceres","Calvitero","Torreón, Candelario"],
"pico-del-obispo":["Pico del Obispo, Moratalla","Revolcadores"],
"aitxuri":["Aitxuri","Aketegi"],
"san-lorenzo":["San Lorenzo, Ezcaray","Pico San Lorenzo, La Rioja"],
"alto-de-las-barracas":["Cerro Calderón, Valencia","Alto de las Barracas"],
"pena-vieja":["Peña Vieja, Cantabria"],
"torrecerredo":["Torrecerredo","Torre Cerredo"],
"teide":["Teide, Tenerife"],
"puig-major":["Puig Major, Mallorca"],
"el-chullo":["Chullo, Almería","Chullo"],
"el-torreon-cadiz":["El Torreón, Grazalema","Torreón, Cádiz"],
"cumbre-de-los-bonales":["Los Bonales, Huelva","Cumbre de los Bonales"],
"moncayo":["Moncayo, Zaragoza","Pico de San Miguel, Moncayo"],
"pico-de-las-nieves":["Pico de las Nieves, Gran Canaria"],
"las-cabras":["Las Cabras, Albacete","Sierra de las Cabras"],
"pico-del-amor":["Pico del Amor, Ciudad Real"],
"cerro-mogorrita":["Mogorrita, Cuenca","Cerro de San Felipe"],
"rocigalgo":["Rocigalgo"],
"almanzor":["Almanzor, Ávila"],
"san-millan":["San Millán, Burgos","Pico San Millán"],
"pena-prieta-sur":["Peña Prieta, Palencia","Peña Prieta"],
"canchal-de-la-ceja":["Canchal de la Ceja"],
"cuchillejo":["Cuchillejo, Valladolid","El Cuchillejo"],
"tentudia":["Tentudía, Badajoz","Cerro de Tentudía"],
"gorbea":["Gorbea"],
"la-tinosa":["La Tiñosa, Córdoba","Tiñosa"],
"magina":["Mágina, Jaén","Pico Mágina"],
"la-maroma":["La Maroma, Málaga","Maroma"],
"terril":["Terril, Sevilla","Cerro Terril"],
"penarroya-javalambre":["Peñarroya, Teruel","Javalambre, Teruel"],
"costa-cabirolera":["Costa Cabirolera","Costa Cabriolera"],
"puigmal":["Puigmal, Girona","Puigmal"],
"caro":["Mont Caro","El Caro, Tarragona"],
"pilar":["Pico Pilar, Coruña","Monte Pilar, Montes do Bocelo","Bocelo"],
"mustallar":["Mustallar","Tres Bispos, Ancares"],
"faro":["Monte Faro, Pontevedra","Faro, Rodeiro"],
"aitana":["Aitana, Alicante"],
"penagolosa":["Penyagolosa","Peñagolosa"],
"la-maliciosa":["La Maliciosa"],
"cabezas-de-hierro":["Cabeza de Hierro Mayor","Cabezas de Hierro"],
"valdemartin":["Valdemartín"],
"posets":["Posets, Huesca","Tuca de Posets"],
"monte-perdido":["Monte Perdido"],
"vignemale":["Vignemale","Pique Longue"],
"veleta":["Veleta, Granada"],
"el-ocejon":["Ocejón"],
"montarto":["Montardo","Montarto"],
"el-teleno":["Teleno, León"],
"roque-de-los-muchachos":["Roque de los Muchachos"],
}
out={}
for k,qs in Q.items():
    res=[]
    for q in qs:
        url="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode({"q":q,"format":"json","limit":5,"extratags":1,"countrycodes":"es,fr"})
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30))
        except Exception as e:
            r=[]; print(k,q,"ERR",e,file=sys.stderr)
        time.sleep(1.1)
        for x in r:
            res.append({"q":q,"name":x.get("name"),"cls":x["class"]+"/"+x["type"],"lat":float(x["lat"]),"lon":float(x["lon"]),"ele":(x.get("extratags") or {}).get("ele"),"osm":x["osm_type"]+"/"+str(x["osm_id"]),"disp":x["display_name"][:90]})
    out[k]=res
    pk=[x for x in res if x["cls"] in("natural/peak","natural/volcano")]
    print(k, "|", "; ".join(f'{x["name"]} {x["lat"]:.4f},{x["lon"]:.4f} ele={x["ele"]} {x["osm"]}' for x in pk[:3]) or "NO PEAK: "+"; ".join(f'{x["name"]} {x["cls"]}' for x in res[:3]))
json.dump(out,open("/tmp/build/osm.json","w"),ensure_ascii=False,indent=1)
