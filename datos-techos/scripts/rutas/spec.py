# Waypoints por ruta: (nombre, lat, lon, tipo, consulta_nominatim|None)
# tipo: inicio|cima|refugio|collado|paso|lago|via
# modo: 'ida-vuelta' (vuelve por el mismo camino), 'circular' (lista completa), 'circular-auto' (vuelta penalizando la ida), 'lineal'
S={}
def R(key,modo,wps,conf,nota=''): S[key]=dict(modo=modo,wps=wps,conf=conf,nota=nota)
R('penalara-0','circular',[
 ('Puerto de Cotos',40.8226,-3.9625,'inicio','Puerto de Cotos'),
 ('Collado de Dos Hermanas',40.8405,-3.9640,'collado',['Dos Hermanas','Hermana Menor']),
 ('Peñalara',40.8500,-3.9561,'cima',None),
 ('Risco de los Claveles',40.8560,-3.9500,'paso','Risco de los Claveles'),
 ('Laguna de los Pájaros',40.8556,-3.9433,'lago','Laguna de los Pájaros'),
 ('Laguna Grande de Peñalara',40.8395,-3.9530,'lago','Laguna Grande de Peñalara'),
 ('Puerto de Cotos',40.8226,-3.9625,'inicio',None)],'media')
R('penalara-1','circular',[
 ('La Granja (Caserío de Urgel)',40.9000,-3.9990,'inicio',None),
 ('Choza de Aranguez',40.8640,-3.9800,'refugio','Aranguez'),
 ('Collado de Dos Hermanas',40.8405,-3.9640,'collado',None),
 ('Peñalara',40.8500,-3.9561,'cima',None),
 ('Risco de los Claveles',40.8560,-3.9500,'paso',None),
 ('Puerto de los Neveros',40.8640,-3.9420,'collado','Neveros'),
 ('Choza de Aranguez',40.8640,-3.9800,'refugio',None),
 ('La Granja (Caserío de Urgel)',40.9000,-3.9990,'inicio',None)],'media')
R('aneto-0','ida-vuelta',[
 ('La Besurta',42.6418,0.6650,'inicio','La Besurta'),
 ('Refugio de La Renclusa',42.6466,0.6572,'refugio','Refugio de la Renclusa'),
 ('Portillón Superior',42.6375,0.6468,'collado','Portillón Superior'),
 ('Collado de Coronas',42.6290,0.6520,'collado','Collado de Coronas'),
 ('Aneto',42.6311,0.6566,'cima',None)],'media','El tramo por el glaciar no tiene senda: va en línea recta entre hitos.')
R('aneto-1','ida-vuelta',[
 ('Puente de Coronas',42.6030,0.6300,'inicio','Puente de Coronas'),
 ('Ibonet de Coronas',42.6140,0.6400,'lago','Ibonet de Coronas'),
 ('Ibón inferior de Coronas',42.6215,0.6470,'lago',['Ibón inferior de Coronas','Ibones de Coronas']),
 ('Collado de Coronas',42.6290,0.6520,'collado',None),
 ('Aneto',42.6311,0.6566,'cima',None)],'media')
R('mulhacen-0','circular',[
 ('Hoya del Portillo',36.9890,-3.3280,'inicio','Hoya del Portillo'),
 ('Refugio Poqueira',37.0330,-3.3300,'refugio','Refugio Poqueira'),
 ('Collado (cruce GR-411a)',37.0380,-3.3150,'collado',None),
 ('Mulhacén II',37.0480,-3.3100,'via',['Mulhacén II','Mulhacén 2']),
 ('Mulhacén',37.0534,-3.3116,'cima',None),
 ('Laguna de la Caldera',37.0530,-3.3215,'lago','Laguna de la Caldera'),
 ('Refugio Poqueira',37.0330,-3.3300,'refugio',None),
 ('Hoya del Portillo',36.9890,-3.3280,'inicio',None)],'media')
R('pico-del-lobo-0','ida-vuelta',[
 ('Aparcamiento La Pinilla',41.2050,-3.4760,'inicio','La Pinilla'),
 ('Collado del Aventadero',41.1900,-3.4800,'collado','Aventadero'),
 ('Pico del Lobo',41.1832,-3.4663,'cima',None)],'alta')
R('pica-destats-0','ida-vuelta',[
 ('Aparcamiento Pla de Boet',42.6650,1.4300,'inicio','Pla de Boet'),
 ('Refugi de Vall Ferrera',42.6680,1.4195,'refugio',['Refugi de Vallferrera','Vall Ferrera']),
 ('Estany de Sotllo',42.6700,1.4060,'lago','Estany de Sotllo'),
 ("Estany d'Estats",42.6730,1.4020,'lago',"Estany d'Estats"),
 ('Port de Sotllo',42.6750,1.3960,'collado','Port de Sotllo'),
 ('Cruce con la ruta francesa (hacia la Coumette)',42.6720,1.3900,'paso','Coumette'),
 ("Pica d'Estats",42.6669,1.3979,'cima',None)],'media')
R('mesa-de-los-tres-reyes-0','ida-vuelta',[
 ('Refugio de Linza',42.9560,-0.8120,'inicio','Refugio de Linza'),
 ('Collado de Linzola',42.9500,-0.7800,'collado',['Collado de Linzola','Linzola']),
 ('Foya de la Solana',42.9380,-0.7600,'via',None),
 ('Mesa de los Tres Reyes',42.9194,-0.7275,'cima',None)],'media')
R('pena-trevinca-0','ida-vuelta',[
 ('Aparcamiento Laguna de los Peces',42.1760,-6.7480,'inicio','Laguna de los Peces'),
 ('Refugio de Riopedro',42.1950,-6.7700,'refugio','Riopedro'),
 ('Majada de Trevinca',42.2300,-6.7850,'via',['Majada de Trevinca','Trevinca']),
 ('Peña Trevinca',42.2424,-6.7961,'cima',None)],'media')
R('el-torreon-caceres-0','ida-vuelta',[
 ('Plataforma del Travieso',40.3270,-5.7380,'inicio',['El Travieso','Travieso']),
 ('Canchal de la Ceja',40.3045,-5.7289,'cima',None),
 ('Paso del Diablo',40.2960,-5.7370,'paso',['Paso del Diablo','Calvitero']),
 ('El Torreón / Calvitero',40.2921,-5.7408,'cima',None)],'media')
R('pico-del-obispo-0','circular-auto',[
 ('Inazares',38.0595,-2.2210,'inicio','Inazares'),
 ('Majal de la Sima',38.0640,-2.2470,'via',['Majal de la Sima','La Sima']),
 ('Pico del Obispo',38.0681,-2.2626,'cima',None),
 ('Inazares',38.0595,-2.2210,'inicio',None)],'baja')
R('aitxuri-0','ida-vuelta',[
 ('Santuario de Arantzazu',42.9790,-2.3980,'inicio',['Arantzazu']),
 ('Collado de Elorrola',42.9730,-2.3720,'collado',['Elorrola']),
 ('Ermita de Urbia',42.9690,-2.3560,'via','Urbia'),
 ('Aketegi / Aitxuri',42.9588,-2.3300,'cima',None)],'media')
R('san-lorenzo-0','circular',[
 ('Aparcamiento de Valdezcaray',42.2700,-2.9720,'inicio','Valdezcaray'),
 ('Llegada telesilla Colocobia',42.2520,-2.9800,'via',['Colocobia']),
 ('San Lorenzo',42.2426,-2.9726,'cima',None),
 ('Llegada telesilla Campos Blancos',42.2490,-2.9620,'via',['Campos Blancos']),
 ('Collado (1.888 m)',42.2560,-2.9600,'collado',None),
 ('Aparcamiento de Valdezcaray',42.2700,-2.9720,'inicio',None)],'baja','Las pistas de esquí no siempre están como camino en los mapas abiertos.')
R('alto-de-las-barracas-0','circular-auto',[
 ('Inicio (cruce de la pista)',40.0650,-1.0800,'inicio',None),
 ('Pino de Vicente Tortajada',40.0700,-1.0870,'via','Pino Vicente'),
 ('Alto de las Barracas',40.0773,-1.0907,'cima',None),
 ('Collado del Buey',40.0700,-1.0780,'collado','Collado del Buey'),
 ('Inicio (cruce de la pista)',40.0650,-1.0800,'inicio',None)],'baja')
R('pena-vieja-0','ida-vuelta',[
 ('El Cable (teleférico de Fuente Dé)',43.1600,-4.8110,'inicio','El Cable'),
 ('Desvío a La Canalona',43.1700,-4.8070,'via',None),
 ('Collado de La Canalona',43.1720,-4.8040,'collado','Canalona'),
 ('Peña Vieja',43.1740,-4.8101,'cima',None)],'media')
R('torrecerredo-0','ida-vuelta',[
 ('Collado de Pandébano',43.2180,-4.8000,'inicio','Pandébano'),
 ('Refugio de Urriellu',43.2020,-4.8160,'refugio','Refugio de Urriellu'),
 ('Brecha de los Cazadores',43.2000,-4.8240,'paso','Brecha de los Cazadores'),
 ('Horcada Arenera',43.2000,-4.8400,'collado','Horcada Arenera'),
 ('Torrecerredo',43.1978,-4.8529,'cima',None)],'baja','Último tramo de trepada sin senda en los mapas.')
R('teide-0','ida-vuelta',[
 ('Aparcamiento de Montaña Blanca',28.2560,-16.6130,'inicio','Montaña Blanca'),
 ('Refugio de Altavista',28.2665,-16.6330,'refugio','Refugio de Altavista'),
 ('La Rambleta',28.2700,-16.6390,'via','La Rambleta'),
 ('Teide',28.2727,-16.6423,'cima',None)],'alta')
R('puig-major-0','ida-vuelta',[
 ('Aparcamiento Ma-10 (km 37,7)',39.7950,2.7740,'inicio',None),
 ('Collado / valla militar',39.8000,2.7820,'collado',['Cases de neu','Coll des Prat']),
 ('Puig Major',39.8072,2.7941,'cima',None)],'baja','Zona militar: el tramo final sigue la pista militar.')
# Techos provinciales y cumbres emblemáticas (ficha breve: solo inicio y cima)
R('el-chullo-0','ida-vuelta',[('Puerto de La Ragua',37.0960,-3.0330,'inicio','Puerto de la Ragua'),('El Chullo',37.095,-3.0001,'cima',None)],'media')
R('el-torreon-cadiz-0','ida-vuelta',[('Aparcamiento A-372 (Benamahoma–Puerto del Boyar)',36.7760,-5.4180,'inicio',['El Torreón','Puerto del Boyar']),('El Torreón',36.7657,-5.4225,'cima',None)],'baja')
R('cumbre-de-los-bonales-0','ida-vuelta',[('Arroyomolinos de León',38.0180,-6.4230,'inicio','Arroyomolinos de León'),('Los Bonales',38.0456,-6.3667,'cima',None)],'baja')
R('moncayo-0','ida-vuelta',[('Santuario de la Virgen del Moncayo',41.7830,-1.8200,'inicio',['Santuario del Moncayo','Virgen del Moncayo']),('Moncayo (San Miguel)',41.7872,-1.8397,'cima',None)],'media')
R('pico-de-las-nieves-0','ida-vuelta',[('Llanos de la Pez',27.9700,-15.5850,'inicio','Llanos de la Pez'),('Pico de las Nieves',27.9619,-15.5718,'cima',None)],'media')
R('las-cabras-0','ida-vuelta',[('Cortijos de la Carrasca',38.0800,-2.3700,'inicio','La Carrasca'),('Las Cabras',38.0659,-2.3913,'cima',None)],'baja')
R('pico-del-amor-0','ida-vuelta',[('Las Ventas con Peña Aguilera (finca La Peralosa)',39.5880,-4.1200,'inicio','Peralosa'),('Pico del Amor',39.5739,-4.1479,'cima',None)],'baja')
R('cerro-mogorrita-0','ida-vuelta',[('Puerto del Cubillo',40.3600,-1.7500,'inicio',['Cubillo']),('Cerro Mogorrita',40.3447,-1.7714,'cima',None)],'baja')
R('rocigalgo-0','ida-vuelta',[('Aparcamiento Las Becerras',39.5550,-4.6050,'inicio','Becerras'),('Rocigalgo',39.5275,-4.6157,'cima',None)],'baja')
R('almanzor-0','ida-vuelta',[('Plataforma de Gredos',40.2720,-5.2290,'inicio','Plataforma de Gredos'),('Refugio Elola (Laguna Grande)',40.2530,-5.2750,'refugio','Refugio Elola'),('Portilla del Crampón',40.2470,-5.2920,'collado',['Portilla del Crampón','Crampón']),('Almanzor',40.246,-5.2975,'cima',None)],'media')
R('san-millan-0','ida-vuelta',[('Área Recreativa de Zarcia',42.2700,-3.2200,'inicio','Zarcia'),('San Millán',42.2319,-3.2063,'cima',None)],'baja','Subida por la ruta de las cascadas; la vuelta real pudo ser distinta.')
R('pena-prieta-sur-0','ida-vuelta',[('Cardaño de Arriba',42.9860,-4.7270,'inicio','Cardaño de Arriba'),('Laguna de las Lomas',43.0050,-4.7250,'lago',['Las Lomas','Laguna de Las Lomas']),('Pico Tres Provincias',43.0240,-4.7400,'cima','Tres Provincias'),('Peña Prieta Sur',43.0219,-4.7312,'cima',None)],'baja')
R('canchal-de-la-ceja-0','ida-vuelta',[('Plataforma del Travieso',40.3270,-5.7380,'inicio',None),('Canchal de la Ceja',40.3045,-5.7289,'cima',None)],'media')
R('cuchillejo-0','ida-vuelta',[('Camino más cercano (inicio supuesto)',None,None,'inicio',None),('El Cuchillejo',41.5488,-3.996,'cima',None)],'esquematica','El PDF no dice el punto de partida.')
R('tentudia-0','ida-vuelta',[('Monasterio de Tentudía',38.0545,-6.3390,'inicio','Monasterio de Tentudía'),('Cerro de Tentudía',38.0542,-6.3384,'cima',None)],'alta','Se sube en coche; el paseo es mínimo.')
R('gorbea-0','ida-vuelta',[('Murua',42.9790,-2.7280,'inicio','Murua'),('Gorbea',43.0339,-2.7814,'cima',None)],'esquematica','El PDF no dice el punto de partida; se ha supuesto Murua (Álava), que encaja con 800 m de desnivel.')
R('la-maliciosa-0','ida-vuelta',[('La Barranca (Navacerrada)',40.7520,-3.9990,'inicio','La Barranca'),('La Maliciosa',40.7671,-3.9686,'cima',None)],'media')
R('cabezas-de-hierro-0','ida-vuelta',[('Puerto de Navacerrada',40.7860,-4.0070,'inicio','Puerto de Navacerrada'),('Bola del Mundo',40.7860,-3.9810,'cima',['Bola del Mundo','Alto de las Guarramillas']),('Valdemartín',40.7929,-3.9624,'cima',None),('Cabeza de Hierro Mayor',40.7995,-3.9329,'cima',None)],'esquematica','"Varias" ascensiones; se ha supuesto la Cuerda Larga desde el Puerto de Navacerrada.')
R('valdemartin-0','ida-vuelta',[('Puerto de Navacerrada',40.7860,-4.0070,'inicio',None),('Bola del Mundo',40.7860,-3.9810,'cima',['Bola del Mundo','Alto de las Guarramillas']),('Valdemartín',40.7929,-3.9624,'cima',None)],'esquematica','"Varias" ascensiones; se ha supuesto desde el Puerto de Navacerrada.')
R('posets-0','ida-vuelta',[('Aparcamiento de Espigantosa',42.6040,0.4870,'inicio','Espigantosa'),('Refugio Ángel Orús',42.6060,0.4600,'refugio','Refugio Ángel Orús'),('Posets',42.6546,0.4352,'cima',None)],'media')
R('monte-perdido-0','ida-vuelta',[('Pradera de Ordesa',42.6430,-0.0540,'inicio','Pradera de Ordesa'),('Gradas de Soaso',42.6379,0.0000,'paso',None),('Clavijas de Soaso',42.6490,0.0172,'paso',None),('Refugio de Góriz',42.6635,0.0150,'refugio','Refugio de Góriz'),('Monte Perdido',42.6755,0.0344,'cima',None)],'media')
R('vignemale-0','ida-vuelta',[("Barrage d'Ossoue",42.7700,-0.0900,'inicio',['Ossoue','Barrage d’Ossoue']),('Refugio de Bayssellance',42.7560,-0.1180,'refugio',['Bayssellance','Refuge de Baysselance']),('Glaciar de Ossoue',42.7660,-0.1350,'via',None),('Vignemale (Pique Longue)',42.7739,-0.1473,'cima',None)],'media')
R('veleta-0','ida-vuelta',[('Pradollano (base de la estación)',37.0943,-3.3991,'inicio',None),('Hoya de la Mora',37.0930,-3.3870,'via','Hoya de la Mora'),('Veleta',37.056,-3.3657,'cima',None)],'media','Hecha con esquís de montaña: la traza es la de verano.')
R('el-ocejon-0','ida-vuelta',[('Valverde de los Arroyos',41.1270,-3.2290,'inicio','Valverde de los Arroyos'),('El Ocejón',41.1045,-3.2554,'cima',None)],'media')
R('montarto-0','ida-vuelta',[('Pont de Ressec (Valarties)',42.6579,0.8708,'inicio',None),('Refugi de la Restanca',42.6390,0.8630,'refugio','Restanca'),('Montarto',42.6333,0.8753,'cima',None)],'baja')
R('el-teleno-0','ida-vuelta',[('Filiel',42.3600,-6.3340,'inicio','Filiel'),('El Teleno',42.3459,-6.3937,'cima',None)],'media')
R('roque-de-los-muchachos-0','ida-vuelta',[('Morro de la Cebolla (LP-4 km 31)',28.7420,-17.8720,'inicio',['Morro de la Cebolla']),('Roque de los Muchachos',28.7542,-17.8849,'cima',None)],'media')

S['el-torreon-cadiz-0'].update(autoStart=True, roads=['secondary'], minStart=1500)
S['pico-del-amor-0'].update(autoStart=True, minStart=3000)
S['pico-del-amor-0']['wps'][0]=('Inicio supuesto (camino más cercano)',None,None,'inicio',None)
S['pico-del-amor-0']['nota']='El PDF dice que se sube desde Las Ventas con Peña Aguilera por la finca de La Peralosa; no se ha podido situar la finca, así que el inicio es supuesto.'
S['cuchillejo-0'].update(roads=['residential','living_street'], minStart=1500)
S['penalara-1']['conf']='baja'
