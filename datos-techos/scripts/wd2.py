import json, urllib.request, urllib.parse
UA={"User-Agent":"TechosDataset/1.0 (personal project)","Accept":"application/sparql-results+json"}
names=["Peñalara","Aneto","Mulhacén","Pico del Lobo","Pica d'Estats","Mesa de los Tres Reyes","Peña Trevinca","Pena Trevinca","Calvitero","El Torreón","Pico del Obispo","Revolcadores","Aitxuri","Aketegi","San Lorenzo","Monte San Lorenzo","Cerro Calderón","Alto de las Barracas","Peña Vieja","Torrecerredo","Torre Cerredo","Teide","Puig Major","Chullo","Cumbre de los Bonales","Moncayo","Pico de las Nieves","Morro de la Agujereada","Las Cabras","Pico del Amor","Cerro Mogorrita","Mogorrita","Rocigalgo","Almanzor","Pico Almanzor","San Millán","Peña Prieta","Canchal de la Ceja","Cuchillejo","Tentudía","Gorbea","Gorbeia","La Tiñosa","Mágina","La Maroma","Terril","Peñarroya","Javalambre","Costa Cabirolera","Puigmal","Mont Caro","Monte Caro","Coto da Andoriña","Mustallar","Mostallar","Monte Faro","Faro","Aitana","Peñagolosa","Penyagolosa","La Maliciosa","Cabeza de Hierro","Cabezas de Hierro","Valdemartín","Posets","Monte Perdido","Vignemale","Veleta","Pico Veleta","Ocejón","Pico Ocejón","Montardo","Montarto","Teleno","Roque de los Muchachos"]
vals=" ".join('"%s"@es'%n.replace('"','') for n in names)
q=f'''SELECT ?name ?i ?c ?ele ?d WHERE {{ VALUES ?name {{ {vals} }} ?i rdfs:label ?name. ?i wdt:P625 ?c. ?i wdt:P17 ?co. FILTER(?co IN (wd:Q29,wd:Q142)) OPTIONAL{{?i wdt:P2044 ?ele}} OPTIONAL{{?i schema:description ?d FILTER(lang(?d)="es")}} }}'''
raw=urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql",data=urllib.parse.urlencode({"query":q}).encode(),headers=UA),timeout=120).read(); open("/tmp/build/wd2raw.json","wb").write(raw); r=json.loads(raw)
rows=[]
for b in r["results"]["bindings"]:
    if not b["c"]["value"].startswith("Point"): continue
    lo,la=map(float,b["c"]["value"][6:-1].split())
    rows.append(dict(name=b["name"]["value"],qid=b["i"]["value"].split("/")[-1],lat=la,lon=lo,ele=b.get("ele",{}).get("value"),desc=b.get("d",{}).get("value","")))
json.dump(rows,open("/tmp/build/wd2.json","w"),ensure_ascii=False,indent=0)
print(len(rows))
