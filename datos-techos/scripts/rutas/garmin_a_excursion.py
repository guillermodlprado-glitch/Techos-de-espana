#!/usr/bin/env python3
"""Convierte un track del Garmin (.gpx o .fit) en una excursión de la web.

Uso:
  python3 garmin_a_excursion.py RUTA_AL_FICHERO --titulo "Peñalara por Cotos" \
      [--id penalara-cotos-2027] [--picos penalara] [--tipo cumbre|travesia|senderismo|esqui|otra] \
      [--dificultad "Fácil +"] [--exigencia Media] [--descripcion "texto"] [--companeros "Ana,Luis"] \
      [--web /mnt/project-files/web] [--sin-relieve]

Qué hace:
  1. Lee los puntos (lat, lon, altitud, hora). Si el fichero no trae altitud, la pide al modelo de relieve.
  2. Calcula distancia, desnivel positivo, tiempo total y fecha.
  3. Escribe web/rutas/<id>.geojson (mismo formato que las rutas del PDF, con trackCalidad "gps"),
     copia el original a web/rutas/<id>.gpx (o .fit) y genera web/rutas/<id>-relieve.geojson con curvas de nivel.
  4. Añade (o actualiza, si ya existe ese id) la entrada en web/data/excursiones.json.
Para .fit hace falta: pip install fitparse
"""
import argparse, datetime, json, math, os, re, shutil, sys, unicodedata, urllib.request, xml.etree.ElementTree as ET

def hav(a, b, c, d):
    p = math.radians
    x = math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(x))

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]

def leer_gpx(f):
    t = ET.parse(f).getroot()
    pts = []
    for el in t.iter():
        if el.tag.endswith('trkpt') or el.tag.endswith('rtept'):
            ele = tim = None
            for c in el:
                if c.tag.endswith('ele'): ele = float(c.text)
                if c.tag.endswith('time'): tim = c.text
            pts.append((float(el.get('lat')), float(el.get('lon')), ele, tim))
    nombre = next((c.text for c in t.iter() if c.tag.endswith('name') and c.text), None)
    return pts, nombre

def leer_fit(f):
    from fitparse import FitFile
    pts = []
    for m in FitFile(f).get_messages('record'):
        v = {d.name: d.value for d in m}
        if v.get('position_lat') is None: continue
        k = 180 / 2 ** 31
        ele = v.get('enhanced_altitude', v.get('altitude'))
        tim = v.get('timestamp')
        pts.append((v['position_lat'] * k, v['position_long'] * k, ele, tim.isoformat() + 'Z' if tim else None))
    return pts, None

# --- relieve (AWS Terrain Tiles, formato Terrarium) ---
_T = {}
def _tile(z, x, y):
    if (z, x, y) not in _T:
        import numpy as np, io
        from PIL import Image
        d = urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', timeout=60).read()
        a = np.asarray(Image.open(io.BytesIO(d)).convert('RGB')).astype(float)
        _T[(z, x, y)] = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768
    return _T[(z, x, y)]
def _merc(lat, lon, z):
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
def _unmerc(x, y, z):
    n = 2 ** z * 256
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), x / n * 360 - 180
def elev(lat, lon, z=13):
    x, y = _merc(lat, lon, z); X, Y = int(x), int(y)
    return float(_tile(z, X // 256, Y // 256)[Y % 256, X % 256])
def relieve(coords):
    import numpy as np
    from scipy.ndimage import gaussian_filter
    from skimage.measure import find_contours
    from shapely.geometry import LineString
    lons = [c[0] for c in coords]; lats = [c[1] for c in coords]
    mlat = max(0.012, (max(lats) - min(lats)) * .18); mlon = max(0.016, (max(lons) - min(lons)) * .18)
    lat0, lat1, lon0, lon1 = min(lats) - mlat, max(lats) + mlat, min(lons) - mlon, max(lons) + mlon
    span = max((lat1 - lat0) * 111, (lon1 - lon0) * 111 * math.cos(math.radians(lat0)))
    z = 13 if span < 14 else 12
    x0, y1 = _merc(lat0, lon0, z); x1, y0 = _merc(lat1, lon1, z)
    X0, X1, Y0, Y1 = int(x0), int(x1) + 1, int(y0), int(y1) + 1
    g = np.zeros((Y1 - Y0, X1 - X0))
    for ty in range(Y0 // 256, (Y1 - 1) // 256 + 1):
        for tx in range(X0 // 256, (X1 - 1) // 256 + 1):
            t = _tile(z, tx, ty)
            ax0, ax1, ay0, ay1 = max(X0, tx * 256), min(X1, tx * 256 + 256), max(Y0, ty * 256), min(Y1, ty * 256 + 256)
            g[ay0 - Y0:ay1 - Y0, ax0 - X0:ax1 - X0] = t[ay0 - ty * 256:ay1 - ty * 256, ax0 - tx * 256:ax1 - tx * 256]
    g = gaussian_filter(g, 1.0)
    step = next(s for s in (10, 20, 25, 50, 100, 200) if (g.max() - g.min()) / s <= 28)
    feats = []
    for lv in np.arange(math.ceil(g.min() / step) * step, g.max(), step):
        ls_all = []
        for c in find_contours(g, lv):
            if len(c) < 6: continue
            ls = LineString([(_unmerc(X0 + x + .5, Y0 + y + .5, z)[1], _unmerc(X0 + x + .5, Y0 + y + .5, z)[0]) for y, x in c]).simplify(0.00012 if z == 13 else 0.0002)
            if ls.length >= 0.002: ls_all.append([[round(a, 5), round(b, 5)] for a, b in ls.coords])
        if ls_all:
            feats.append({'type': 'Feature', 'properties': {'ele': int(lv), 'maestra': int(lv) % (step * 5) == 0},
                          'geometry': {'type': 'MultiLineString', 'coordinates': ls_all}})
    return {'type': 'FeatureCollection', 'properties': {'equidistancia': step, 'bbox': [round(lon0, 5), round(lat0, 5), round(lon1, 5), round(lat1, 5)],
            'fuente': 'AWS Terrain Tiles (Terrarium)'}, 'features': feats}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fichero'); ap.add_argument('--titulo'); ap.add_argument('--id')
    ap.add_argument('--picos', default=''); ap.add_argument('--tipo', default='cumbre')
    ap.add_argument('--dificultad', default=''); ap.add_argument('--exigencia', default='')
    ap.add_argument('--descripcion', default=''); ap.add_argument('--companeros', default='')
    ap.add_argument('--web', default='/mnt/project-files/web'); ap.add_argument('--sin-relieve', action='store_true')
    a = ap.parse_args()
    ext = os.path.splitext(a.fichero)[1].lower()
    pts, nombre = leer_fit(a.fichero) if ext == '.fit' else leer_gpx(a.fichero)
    if len(pts) < 2: sys.exit('El fichero no tiene puntos de track.')
    titulo = a.titulo or nombre or os.path.basename(a.fichero)
    fecha = next((p[3][:10] for p in pts if p[3]), None)
    rid = a.id or slug(f'{titulo}-{fecha or ""}')
    if any(p[2] is None for p in pts):
        pts = [(la, lo, e if e is not None else elev(la, lo), t) for la, lo, e, t in pts]
    # filtrar puntos casi duplicados (< 3 m) y suavizar la altitud para el desnivel
    f = [pts[0]]
    for p in pts[1:]:
        if hav(f[-1][0], f[-1][1], p[0], p[1]) >= 3: f.append(p)
    pts = f
    dist = [0.0]
    for p, q in zip(pts, pts[1:]): dist.append(dist[-1] + hav(p[0], p[1], q[0], q[1]))
    up = 0; ref = pts[0][2]
    for p in pts[1:]:
        if p[2] - ref > 3: up += p[2] - ref; ref = p[2]
        elif ref - p[2] > 3: ref = p[2]
    horas = None
    if pts[0][3] and pts[-1][3]:
        t0 = datetime.datetime.fromisoformat(pts[0][3].replace('Z', '+00:00')); t1 = datetime.datetime.fromisoformat(pts[-1][3].replace('Z', '+00:00'))
        horas = round((t1 - t0).total_seconds() / 3600, 2)
    paso = max(1, len(pts) // 2000)  # como mucho ~2000 puntos en la web
    line = [[round(p[1], 6), round(p[0], 6), round(p[2], 1)] for p in pts[::paso]]
    if line[-1][:2] != [round(pts[-1][1], 6), round(pts[-1][0], 6)]: line.append([round(pts[-1][1], 6), round(pts[-1][0], 6), round(pts[-1][2], 1)])
    cima = max(pts, key=lambda p: p[2])
    feats = [{'type': 'Feature', 'properties': {'tipo': 'recorrido', 'idaYVuelta': False}, 'geometry': {'type': 'LineString', 'coordinates': line}},
             {'type': 'Feature', 'properties': {'nombre': 'Inicio', 'tipo': 'inicio', 'ele': round(pts[0][2])}, 'geometry': {'type': 'Point', 'coordinates': [round(pts[0][1], 6), round(pts[0][0], 6)]}},
             {'type': 'Feature', 'properties': {'nombre': 'Punto más alto', 'tipo': 'cima', 'ele': round(cima[2])}, 'geometry': {'type': 'Point', 'coordinates': [round(cima[1], 6), round(cima[0], 6)]}}]
    km = [round(d / 1000, 3) for d in dist]; ele = [round(p[2]) for p in pts]; s = max(1, len(km) // 300)
    props = {'id': rid, 'pico': (a.picos.split(',')[0] if a.picos else None), 'ruta': titulo, 'calidad': 'gps', 'confianza': 'gps',
             'motivosConfianza': [], 'idaYVuelta': False, 'distanciaKm': round(dist[-1] / 1000, 1), 'desnivelCalculado': round(up),
             'altMin': min(ele), 'altMax': max(ele), 'kmSinSenda': 0, 'nota': '', 'perfil': {'km': km[::s], 'ele': ele[::s]},
             'fuente': f'Track GPS del Garmin ({os.path.basename(a.fichero)})', 'generado': datetime.date.today().isoformat()}
    os.makedirs(f'{a.web}/rutas', exist_ok=True)
    json.dump({'type': 'FeatureCollection', 'properties': props, 'features': feats}, open(f'{a.web}/rutas/{rid}.geojson', 'w'), ensure_ascii=False, separators=(',', ':'))
    shutil.copy(a.fichero, f'{a.web}/rutas/{rid}{ext}')
    if not a.sin_relieve:
        json.dump(relieve(line), open(f'{a.web}/rutas/{rid}-relieve.geojson', 'w'), ensure_ascii=False, separators=(',', ':'))
    exc_f = f'{a.web}/data/excursiones.json'
    exc = json.load(open(exc_f)) if os.path.exists(exc_f) else []
    entrada = dict(id=rid, titulo=titulo, fecha=(datetime.date.fromisoformat(fecha).strftime('%d/%m/%Y') if fecha else ''), fechaISO=fecha,
                   tipo=a.tipo, picos=[p for p in a.picos.split(',') if p], rutaRef=None, distanciaKm=props['distanciaKm'],
                   desnivel=round(up), desnivelCalculado=round(up), tiempo=(f'{int(horas)} h {round(horas % 1 * 60)} min' if horas else ''),
                   dificultad=a.dificultad, exigencia=a.exigencia, descripcion=a.descripcion, track=f'rutas/{rid}.geojson',
                   relieve=None if a.sin_relieve else f'rutas/{rid}-relieve.geojson', gpx=f'rutas/{rid}{ext}', trackCalidad='gps', confianza='gps',
                   motivosConfianza=[], idaYVuelta=False, nota='', fuente='garmin', fotos=[], companeros=[c.strip() for c in a.companeros.split(',') if c.strip()])
    exc = [e for e in exc if e['id'] != rid] + [entrada]
    json.dump(exc, open(exc_f, 'w'), ensure_ascii=False, indent=1)
    print(f'OK {rid}: {props["distanciaKm"]} km, +{round(up)} m, {entrada["tiempo"]}. Añadida a {exc_f}')

if __name__ == '__main__':
    main()
