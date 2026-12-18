"""Genera web/data/gastronomia.json a partir de picos.json (textos del autor) + restaurantes de ejemplo.
Los textos de gastronomía se copian tal cual del PDF (picos.json -> entorno.gastronomia).
Restaurantes: ejemplos bien valorados buscados en dic-2026 (GastroRanking, Guía Michelin, Guía Repsol,
oficinas de turismo). 'mapa' es una búsqueda de Google Maps por nombre + localidad.
Para añadir hoteles o recomendaciones del autor: rellenar ALOJAMIENTOS / RECOMENDACIONES_AUTOR y volver a ejecutar.
"""
import json, os, urllib.parse
BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, '..', '..', '..'))
picos = json.load(open(os.path.join(ROOT, 'datos-techos', 'picos.json'), encoding='utf-8'))
GR = 'GastroRanking'

def maps(nombre, loc):
    return 'https://www.google.com/maps/search/?api=1&query=' + urllib.parse.quote(f'{nombre}, {loc}')

def R(nombre, localidad, destaca, fuente, nota=None, opiniones=None, web=None, fuenteNombre=GR, provincia=''):
    d = {'nombre': nombre, 'localidad': localidad, 'destaca': destaca,
         'valoracion': {'fuente': fuenteNombre, 'nota': nota, 'opiniones': opiniones} if (nota or fuenteNombre != GR) else None,
         'web': web, 'mapa': maps(nombre, f'{localidad} {provincia}'.strip()), 'fuente': fuente}
    if d['valoracion'] and d['valoracion']['nota'] is None: d['valoracion'].pop('nota'); d['valoracion'].pop('opiniones')
    return d

G = 'https://gastroranking.es/restaurantes/'
REST = {
 'penalara': ('La Granja de San Ildefonso (vertiente segoviana)', [
   R('Casa Zaca', 'Real Sitio de San Ildefonso', 'Judiones de La Granja, cordero y rabo', G+'segovia/real-sitio-de-san-ildefonso', 8.6, 3645, provincia='Segovia'),
   R('Restaurante Reina XIV', 'Real Sitio de San Ildefonso', 'Cochinillo y cordero asados; recomendado en la Guía Michelin', 'https://guide.michelin.com/mx/es/castilla-y-leon/san-ildefonso-o-la-granja/restaurante/reina-xiv', 9.1, 1165, provincia='Segovia'),
   R('La Fundición', 'Real Sitio de San Ildefonso', 'Cochinillo y croquetas; recomendado en la Guía Michelin', 'https://guide.michelin.com/ar/es/castilla-y-leon/san-ildefonso-o-la-granja/restaurante/la-fundicion', 8.9, 1365, provincia='Segovia'),
 ]),
 'aneto': ('Valle de Benasque', [
   R('El Fogón del Valle', 'Benasque', 'Carnes a la brasa y cocina del valle', G+'huesca/benasque/', 8.7, provincia='Huesca'),
   R('La Borda del Mastín', 'Benasque', 'Chuletón y carnes de la zona', G+'huesca/benasque/', 8.6, provincia='Huesca'),
   R('El Veedor de Viandas', 'Benasque', 'Tapas, embutidos y jamón', G+'huesca/benasque/', 8.5, provincia='Huesca'),
 ]),
 'mulhacen': ('La Alpujarra (Capileira y Trevélez)', [
   R('El Corral del Castaño', 'Capileira', 'Cocina alpujarreña en la plaza del pueblo', G+'granada/capileira', 8.8, 3725, provincia='Granada'),
   R('Bar El Tinao', 'Capileira', 'Tapas y platos de la Alpujarra', G+'granada/capileira', 8.6, 1008, provincia='Granada'),
   R('Mesón Joaquín', 'Trevélez', 'Jamón de Trevélez y plato alpujarreño', G+'granada/trevelez', 8.9, 3008, provincia='Granada'),
   R('Mesón Haraicel', 'Trevélez', 'Cocina casera alpujarreña', G+'granada/trevelez', 8.9, 1877, provincia='Granada'),
 ]),
 'pico-del-lobo': ('Riaza y los pueblos negros', [
   R('DeCasa', 'Riaza', 'Lechazo asado en horno de leña', 'https://www.cronista.com/espana/viajes-recetas/donde-comer-en-riaza-el-restaurante-parrilla-que-ofrece-uno-de-los-mejores-lechazos-asados-de-castilla-y-leon', web='https://restaurantedecasa.com', fuenteNombre='El Cronista (reportaje)', provincia='Segovia'),
   R('La Fragua', 'Campillo de Ranas', 'Cabrito y cordero asados, sopa castellana', 'https://www.casacochecurro.com/los-mejores-sitios-donde-comer-en-los-pueblos-negros-de-guadalajara.html', fuenteNombre='Casa Coche Curro (guía)', provincia='Guadalajara'),
   R('Mesón Jabalí', 'Majaelrayo', 'Cabrito asado y cocina casera', 'https://www.casacochecurro.com/los-mejores-sitios-donde-comer-en-los-pueblos-negros-de-guadalajara.html', fuenteNombre='Casa Coche Curro (guía)', provincia='Guadalajara'),
 ]),
 'pica-destats': ("Vall Ferrera y Pallars Sobirà", [
   R('Refugi Gall Fer', 'Alins', 'Arroz de montaña y estofado de ternera; muy frecuentado por montañeros', 'https://gastroranking.es/r/refugi-gall-fer_5224/', 8.5, 278, web='https://virosvallferrera.cat/es', provincia='Lleida'),
   R('Hostal Restaurant Noguera', 'Llavorsí', 'Cocina catalana de montaña, arroces y carnes', G+'lleida/llavorsi', 8.4, 482, provincia='Lleida'),
   R('Riberies', 'Llavorsí', 'Butifarra y cocina de montaña', G+'lleida/llavorsi', 7.5, 1207, provincia='Lleida'),
 ]),
 'mesa-de-los-tres-reyes': ('Valles de Roncal y Ansó', [
   R('Venta de Juan Pinto', 'Isaba', 'Migas, cordero y trucha', G+'navarra/izaba', 8.3, 2026, provincia='Navarra'),
   R('Tapia', 'Isaba', 'Cocina casera roncalesa: migas, carne de vacuno', G+'navarra/izaba', 8.8, 1186, provincia='Navarra'),
   R('Borda Chiquin', 'Ansó', 'Migas de pastor y chuletas de cordero', G+'huesca/anso', 7.9, 1506, provincia='Huesca'),
   R('Berari', 'Ansó', 'Cocina de autor con producto del valle', G+'huesca/anso', 8.8, 1457, provincia='Huesca'),
 ]),
 'pena-trevinca': ('Sanabria', [
   R('Asador Casa Paca', 'Puebla de Sanabria', 'Chuletón de ternera de Sanabria a la brasa', 'https://www.sensacionrural.es/blog/restaurantes-puebla-sanabria/', fuenteNombre='Sensación Rural (guía)', provincia='Zamora'),
   R('La Posada de las Misas', 'Puebla de Sanabria', 'Cocina de producto local; en la Guía Repsol', 'https://www.turismocastillayleon.com/en/services/eat/restaurants/misas', fuenteNombre='Guía Repsol / Turismo Castilla y León', provincia='Zamora'),
   R('Posada de la Puebla de Sanabria', 'Puebla de Sanabria', 'Cocina sanabresa tradicional: habones, trucha', 'https://www.guiarepsol.com/es/fichas/restaurante/la-posada-de-la-puebla-de-sanabria-326818/', fuenteNombre='Guía Repsol', provincia='Zamora'),
 ]),
 'el-torreon-caceres': ('Candelario y Béjar', [
   R('Restaurante Artesa', 'Candelario', 'Cocina tradicional con toque moderno; carne morucha', 'https://www.sensacionrural.es/blog/restaurantes-donde-comer-candelario/', fuenteNombre='Sensación Rural (guía)', provincia='Salamanca'),
   R('Restaurante El Ruedo', 'Candelario', 'Patatas revolconas (meneás), chuletón, rabo', 'https://gastroranking.es/r/restaurante-el-ruedo_21806/', fuenteNombre='GastroRanking / Sensación Rural', provincia='Salamanca'),
   R('Mesón La Candela', 'Candelario', 'Cocina charra y carnes a la brasa', 'https://gastroranking.es/r/meson-la-candela_254729/', fuenteNombre='GastroRanking / Sensación Rural', provincia='Salamanca'),
 ]),
 'pico-del-obispo': ('Moratalla y Caravaca de la Cruz', [
   R('Restaurante Sierra de Mazuza', 'Moratalla', 'Migas y cocina del Noroeste murciano', 'https://gastroranking.es/r/restaurante-sierra-de-mazuza_5030', 7.8, 458, provincia='Murcia'),
   R('El Casón de los Reyes', 'Caravaca de la Cruz', 'Cocina murciana tradicional', G+'murcia/caravaca-de-la-cruz/', 8.8, 3139, provincia='Murcia'),
   R('Bar-Restaurante El Progreso', 'Caravaca de la Cruz', 'Cocina casera, alcachofas y carnes', G+'murcia/caravaca-de-la-cruz/', 8.7, 718, provincia='Murcia'),
 ]),
 'aitxuri': ('Oñati', [
   R('Txopekua Jatetxea', 'Oñati', 'Cocina vasca: merluza, carnes, revueltos', G+'gipuzkoa/onati', 8.8, 446, provincia='Gipuzkoa'),
   R('Zelai Zabal', 'Oñati', 'Cocina vasca clásica; recomendado en la Guía Michelin', 'https://guide.michelin.com/ar/es/pais-vasco/onate/restaurante/zelai-zabal', fuenteNombre='Guía Michelin', provincia='Gipuzkoa'),
   R('Mauxka Jatetxea', 'Oñati', 'Bacalao, bonito y arroces', G+'gipuzkoa/onati', 8.4, 571, provincia='Gipuzkoa'),
 ]),
 'san-lorenzo': ('Ezcaray', [
   R('El Portal de Echaurren', 'Ezcaray', 'Alta cocina riojana; estrellas Michelin', 'https://guide.michelin.com/es/es/la-rioja/ezcaray/restaurante/el-portal', 8.8, 3232, provincia='La Rioja'),
   R('Echaurren Tradición', 'Ezcaray', 'Cocina riojana tradicional: croquetas, merluza', G+'la-rioja/ezcaray', 8.8, 3954, provincia='La Rioja'),
   R('Casa Masip', 'Ezcaray', 'Cocina riojana y pinchos', G+'la-rioja/ezcaray', 7.9, 2791, provincia='La Rioja'),
 ]),
 'alto-de-las-barracas': ('Rincón de Ademuz', [
   R('Bar Pitoches', 'Ademuz', 'Menú casero, rabo de toro, foie', 'https://gastroranking.es/r/bar-pitoches_132463/', 8.0, 693, provincia='Valencia'),
   R('Los Centenares', 'Castielfabib', 'Hotel-restaurante con más de 30 años de cocina de la comarca', 'https://www.valenciabonita.es/2025/12/16/comer-territorio/', fuenteNombre='Valencia Bonita (Comer Territorio)', provincia='Valencia'),
 ]),
 'pena-vieja': ('Liébana (Potes y Fuente Dé)', [
   R('Asador Llorente', 'Potes', 'Cocido lebaniego, quesos y carnes a la brasa', 'https://www.guiarepsol.com/es/fichas/restaurante/asador-llorente-334964/', fuenteNombre='Guía Repsol', provincia='Cantabria'),
   R('El Cenador del Capitán', 'Potes', 'Cocido lebaniego y carne tudanca', 'https://www.sensacionrural.es/blog/restaurantes-potes/', web='https://elcenadordelcapitan.com', fuenteNombre='Sensación Rural (guía)', provincia='Cantabria'),
   R('Casa Cayo', 'Potes', 'Cocido, callos y cordero asado; bodega propia', 'https://www.sensacionrural.es/blog/restaurantes-potes/', web='https://casacayo.com', fuenteNombre='Sensación Rural (guía)', provincia='Cantabria'),
 ]),
 'torrecerredo': ('Concejo de Cabrales', [
   R('Sidrería Casa Niembro', 'Cabrales', 'Queso de Cabrales, fabada, cordero', G+'asturias/cabrales', 8.9, 2710, provincia='Asturias'),
   R('Bar Restaurante Los Montañeros', 'Cabrales', 'Fabada, cachopo y queso de Cabrales', G+'asturias/cabrales', 8.4, 1836, provincia='Asturias'),
   R('Hotel Restaurante Sotres', 'Sotres', 'Cocina de montaña en el inicio de la ruta', 'https://www.turismoasturias.es/en/organiza-tu-viaje/donde-comer/hotel-restaurante-sotres', fuenteNombre='Turismo Asturias', provincia='Asturias'),
 ]),
 'teide': ('La Orotava y Vilaflor', [
   R('Guachinche El Cubano', 'La Orotava', 'Guachinche con vistas al valle, cocina casera y vino del país', 'https://guachinchetenerife.com/en/guachinches-en-la-orotava/', fuenteNombre='Guachinche Tenerife (guía)', provincia='Tenerife'),
   R('Casa Pana', 'Vilaflor de Chasna', 'Cabra, conejo y papas', G+'santa-cruz-de-tenerife/vilaflor-de-chasna', 8.7, 2261, provincia='Tenerife'),
   R('Tasca Andrés', 'Vilaflor de Chasna', 'Carne de cabra, quesos y papas', G+'santa-cruz-de-tenerife/vilaflor-de-chasna', 8.8, 1390, provincia='Tenerife'),
 ]),
 'puig-major': ('Sóller y Fornalutx', [
   R('Restaurant Es Turó', 'Fornalutx', 'Frito mallorquín, arroces y tapas', G+'illes-balears/fornalutx', 8.7, 1820, provincia='Mallorca'),
   R("Ca N'Antuna", 'Fornalutx', 'Cocina mallorquina clásica: cordero, frito', G+'illes-balears/fornalutx', 7.4, 2682, provincia='Mallorca'),
   R('Monumento', 'Sóller', 'Porcella, cordero y arroces', G+'illes-balears/soller', 8.8, 1247, provincia='Mallorca'),
 ]),
}
# Picos sin texto propio que comparten zona con uno que sí lo tiene
ZONA_COMPARTIDA = {'veleta': 'mulhacen', 'posets': 'aneto', 'el-ocejon': 'pico-del-lobo'}
# Hueco para el futuro: recomendaciones que haga el autor (id_pico -> lista)
ALOJAMIENTOS = {}            # p.ej. 'aneto': [{'nombre':..,'tipo':'hotel|refugio|casa rural','localidad':..,'web':..,'comentarioAutor':..}]
RECOMENDACIONES_AUTOR = {}   # restaurantes que recomiende el propio autor (mismo formato que restaurantes + comentarioAutor)

out = {'version': 1, 'actualizado': '2026-12-18',
       'nota': ('textoAutor es el texto de gastronomía del PDF de Agustín del Prado, copiado tal cual. '
                'Los restaurantes son ejemplos bien valorados buscados en diciembre de 2026 (no son recomendaciones del autor); '
                'cada uno lleva su fuente y un enlace a Google Maps. alojamientos y recomendacionesAutor están vacíos a la espera de lo que diga el autor.'),
       'plantillas': {
           'restaurante': {'nombre': '', 'localidad': '', 'destaca': '', 'valoracion': {'fuente': '', 'nota': None, 'opiniones': None}, 'web': None, 'mapa': '', 'fuente': ''},
           'alojamiento': {'nombre': '', 'tipo': 'hotel | casa rural | refugio | camping', 'localidad': '', 'web': None, 'mapa': '', 'comentarioAutor': ''}},
       'picos': {}, 'zonaCompartida': ZONA_COMPARTIDA, 'comunidades': {}}
byid = {p['id']: p for p in picos}
for p in picos:
    g = (p.get('entorno') or {}).get('gastronomia')
    if not g: continue
    zona, rs = REST[p['id']]
    out['picos'][p['id']] = {'nombre': p['nombre'], 'comunidades': p['comunidades'], 'provincias': p['provincias'],
        'textoAutor': g, 'zona': zona, 'restaurantes': rs,
        'recomendacionesAutor': RECOMENDACIONES_AUTOR.get(p['id'], []), 'alojamientos': ALOJAMIENTOS.get(p['id'], [])}
assert set(REST) == set(out['picos']), set(REST) ^ set(out['picos'])
coms = sorted({c for p in picos for c in p['comunidades']})
for c in coms:
    ids = [i for i, v in out['picos'].items() if c in v['comunidades']]
    out['comunidades'][c] = {'picos': ids, 'alojamientos': [], 'recomendacionesAutor': []}
for dst in [os.path.join(ROOT, 'web', 'data', 'gastronomia.json'), os.path.join(ROOT, 'datos-techos', 'gastronomia.json')]:
    with open(dst, 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, indent=1)
print(len(out['picos']), 'picos,', sum(len(v['restaurantes']) for v in out['picos'].values()), 'restaurantes,', len(coms), 'comunidades')
for c, v in out['comunidades'].items(): print(' ', c, v['picos'])
