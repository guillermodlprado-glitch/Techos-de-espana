#!/usr/bin/env python3
"""Genera los recorridos aproximados de las ascensiones del PDF.
Fuentes: red de caminos de Overture Maps (derivada de OpenStreetMap) leída de S3,
puntos de paso de Nominatim (OSM) y relieve de los tiles Terrarium (AWS Terrain Tiles).
Uso: python3 build.py [clave ...]
"""
import json, math, os, sys, io, urllib.request, heapq, datetime
import numpy as np
from PIL import Image
import shapely
from shapely.geometry import LineString, MultiLineString
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import S
from fetch import fetch

OUT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('/') else '/home/user/rutas/out'
KEYS = [a for a in sys.argv[1:] if not a.startswith('/')]
os.makedirs(OUT, exist_ok=True)
PICOS = {p['id']: p for p in json.load(open('/mnt/project-files/web/data/picos.json'))}
FIX = json.load(open('cache/wpfix.json'))

# Correcciones manuales a los puntos de paso (lat, lon) o 'drop'
OVR = {
 'aitxuri-0|3': (42.9588, -2.3300),             # vértice Aketegi (revisión)
 'pico-del-lobo-0|1': 'drop',
 'pena-trevinca-0|1': 'drop', 'pena-trevinca-0|2': 'drop',
 'pico-del-obispo-0|1': 'drop',
 'mesa-de-los-tres-reyes-0|2': 'drop',
 'pica-destats-0|5': (42.6769, 1.3991),  # cruce con la ruta francesa, bajando hacia la Coumette
 'aneto-0|0': (42.6790, 0.6500),                # parada de bus de La Besurta
 'posets-0|0': (42.6137, 0.4785),               # Espigantosa (parada de bus)
 'vignemale-0|0': (42.7579, -0.0978),           # presa de Ossoue
 'vignemale-0|2': 'drop',
 'cerro-mogorrita-0|0': (40.3389, -1.7533),     # Puerto de El Cubillo
 'penalara-1|5': (40.8683, -3.9468),            # Puerto de los Neveros
 'teide-0|0': (28.2537, -16.6083),              # aparcamiento de Montaña Blanca (TF-21)
 'pena-vieja-0|1': 'drop',
 'pena-prieta-sur-0|1': 'drop',
 'aneto-1|3': 'drop',
 'pena-vieja-0|0': (43.1541, -4.8053),          # El Cable, en lo alto del cortado
 'cumbre-de-los-bonales-0|0': (38.0236, -6.4225),
 'el-ocejon-0|0': (41.1293, -3.2337),
 'san-lorenzo-0|0': (42.2680, -2.9720),          # aparcamiento bajo de la estación (~1.550 m)
 'moncayo-0|0': (41.7903, -1.8177),             # santuario/albergue (~1.620 m)
 'gorbea-0|0': (42.9741, -2.7348),
}
FOOT = {'path': 1.0, 'footway': 1.0, 'steps': 1.1, 'bridleway': 1.0, 'track': 1.0, 'pedestrian': 1.0,
        'cycleway': 1.1, 'unknown': 1.4, 'unclassified': 1.3, 'service': 1.3, 'residential': 1.3,
        'living_street': 1.3, 'tertiary': 2.5, 'secondary': 5, 'primary': 10, 'trunk': 30}
ROADS = {'unclassified', 'service', 'residential', 'tertiary', 'secondary', 'living_street', 'unknown'}

def hav(lat1, lon1, lat2, lon2):
    p = math.radians
    a = math.sin(p(lat2 - lat1) / 2) ** 2 + math.cos(p(lat1)) * math.cos(p(lat2)) * math.sin(p(lon2 - lon1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(a))

# ---------- relieve (Terrarium) ----------
Z = 13
_tiles = {}
def tile(x, y, z=Z):
    k = (z, x, y)
    if k in _tiles: return _tiles[k]
    f = f'cache/dem/{z}_{x}_{y}.png'
    if not os.path.exists(f):
        os.makedirs('cache/dem', exist_ok=True)
        data = urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', timeout=60).read()
        open(f, 'wb').write(data)
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float64)
    e = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768
    _tiles[k] = e
    return e
def merc(lat, lon, z=Z):
    n = 2 ** z * 256
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y
def unmerc(x, y, z=Z):
    n = 2 ** z * 256
    lon = x / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    return lat, lon
def elev(lat, lon):
    x, y = merc(lat, lon)
    x -= .5; y -= .5
    x0, y0 = int(math.floor(x)), int(math.floor(y)); fx, fy = x - x0, y - y0
    def px(X, Y):
        return tile(X // 256, Y // 256)[Y % 256, X % 256]
    return (px(x0, y0) * (1 - fx) * (1 - fy) + px(x0 + 1, y0) * fx * (1 - fy) +
            px(x0, y0 + 1) * (1 - fx) * fy + px(x0 + 1, y0 + 1) * fx * fy)
def dem_grid(lat0, lon0, lat1, lon1, z=Z):
    x0, y1 = merc(lat0, lon0, z); x1, y0 = merc(lat1, lon1, z)
    X0, X1, Y0, Y1 = int(x0), int(x1) + 1, int(y0), int(y1) + 1
    g = np.zeros((Y1 - Y0, X1 - X0))
    for ty in range(Y0 // 256, (Y1 - 1) // 256 + 1):
        for tx in range(X0 // 256, (X1 - 1) // 256 + 1):
            t = tile(tx, ty, z)
            ax0, ax1 = max(X0, tx * 256), min(X1, tx * 256 + 256)
            ay0, ay1 = max(Y0, ty * 256), min(Y1, ty * 256 + 256)
            g[ay0 - Y0:ay1 - Y0, ax0 - X0:ax1 - X0] = t[ay0 - ty * 256:ay1 - ty * 256, ax0 - tx * 256:ax1 - tx * 256]
    return g, X0, Y0

# ---------- red de caminos ----------
def build_graph(tab):
    geoms = shapely.from_wkb(tab.column('geometry').to_pylist())
    classes = tab.column('class').to_pylist()
    names = [ (n or {}).get('primary') if n else None for n in tab.column('names').to_pylist()]
    routes = tab.column('routes').to_pylist()
    adj = {}; coords = {}; edges = {}
    for g, c, nm, rt in zip(geoms, classes, names, routes):
        if g is None or g.geom_type != 'LineString' or c not in FOOT: continue
        w = FOOT[c]
        if rt and any((r.get('network') or '') in ('lwn', 'rwn', 'nwn', 'iwn') or (r.get('ref') or '').startswith(('GR', 'PR', 'SL')) for r in rt):
            w *= 0.85  # preferir senderos señalizados
        cs = list(g.coords)
        ks = [(round(x, 6), round(y, 6)) for x, y in cs]
        for a, b in zip(ks, ks[1:]):
            if a == b: continue
            d = hav(a[1], a[0], b[1], b[0])
            adj.setdefault(a, []).append((b, d * w, d))
            adj.setdefault(b, []).append((a, d * w, d))
            edges[(a, b)] = edges[(b, a)] = c
    keys = list(adj.keys())
    arr = np.array(keys) if keys else np.zeros((0, 2))
    return adj, keys, arr, edges

def nearest(arr, keys, lat, lon, filt=None):
    if not len(arr): return None, 1e9
    dx = (arr[:, 0] - lon) * math.cos(math.radians(lat)) * 111320
    dy = (arr[:, 1] - lat) * 110540
    d = np.hypot(dx, dy)
    i = int(np.argmin(d))
    return keys[i], float(d[i])

def dijkstra(adj, s, t, penal=None):
    dist = {s: 0}; prev = {}; pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t: break
        if d > dist.get(u, 1e18): continue
        for v, w, _ in adj.get(u, ()):
            if penal and ((u, v) in penal): w *= 6
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if t not in dist: return None
    p = [t]
    while p[-1] != s: p.append(prev[p[-1]])
    return p[::-1]

def nearest_road_start(adj, edges, summit_key, min_m=1200, roads=ROADS):
    """Para cumbres sin punto de partida conocido: el punto de carretera más cercano por la red."""
    dist = {summit_key: 0}; pq = [(0, summit_key)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18): continue
        if d >= min_m:
            for v, w, _ in adj.get(u, ()):
                if edges.get((u, v)) in roads: return u
        for v, w, real in adj.get(u, ()):
            nd = d + real
            if nd < dist.get(v, 1e18): dist[v] = nd; heapq.heappush(pq, (nd, v))
    return None

def plen(pts):
    return sum(hav(a[1], a[0], b[1], b[0]) for a, b in zip(pts, pts[1:]))

def resample(pts, step=20):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = hav(a[1], a[0], b[1], b[0])
        n = int(d // step)
        for i in range(1, n + 1):
            f = i * step / d
            if f < 1: out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        out.append(b)
    return out

def route(key):
    s = S[key]
    pid = key.rsplit('-', 1)[0]
    wps = []
    for i, (n, la, lo, t, q) in enumerate(s['wps']):
        o = OVR.get(f'{key}|{i}')
        if o == 'drop': continue
        if o: la, lo = o
        elif f'{key}|{i}' in FIX: la, lo = FIX[f'{key}|{i}'][:2]
        if t == 'cima' and n == s['wps'][-1][0] and pid in PICOS and key != 'aitxuri-0' and i == len(s['wps']) - 1:
            la, lo = PICOS[pid]['lat'], PICOS[pid]['lon']
        wps.append([n, la, lo, t])
    # circulares que vuelven al inicio: repetir coordenadas exactas del inicio
    if len(wps) > 2 and wps[-1][0] == wps[0][0]: wps[-1][1], wps[-1][2] = wps[0][1], wps[0][2]
    for w in wps:
        for v in wps:
            if v is not w and v[0] == w[0]: v[1], v[2] = w[1], w[2]
    known = [w for w in wps if w[1] is not None]
    lats = [w[1] for w in known]; lons = [w[2] for w in known]
    m = 0.035
    tab = fetch(pid, min(lons) - m, min(lats) - m, max(lons) + m, max(lats) + m)
    adj, keys, arr, edges = build_graph(tab)
    if s.get('autoStart'): wps[0][1] = None
    if wps[0][1] is None:  # inicio desconocido
        sk, _ = nearest(arr, keys, wps[-1][1], wps[-1][2])
        st = nearest_road_start(adj, edges, sk, s.get('minStart', 1200), set(s.get('roads', ROADS)))
        wps[0][1], wps[0][2] = st[1], st[0]
    snaps = []
    for w in wps:
        k, d = nearest(arr, keys, w[1], w[2])
        snaps.append((k, d))
    line = []; offkm = 0; used = set()
    circular_auto = s['modo'] == 'circular-auto'
    for j in range(len(wps) - 1):
        a, b = wps[j], wps[j + 1]
        (ka, da), (kb, db) = snaps[j], snaps[j + 1]
        straight = hav(a[1], a[0 + 1] if False else a[1], a[1], a[2])  # placeholder
        direct = hav(a[1], a[2], b[1], b[2])
        seg = None
        if ka and kb and da < 1200 and db < 1200:
            penal = used if (circular_auto and j == len(wps) - 2) else None
            p = dijkstra(adj, ka, kb, penal)
            if p and plen(p) < 3.2 * direct + 1500:
                seg = p
        if seg is None:
            pts = [(a[2], a[1]), (b[2], b[1])]
            offkm += direct / 1000
        else:
            pts = []
            if da > 25: pts.append((a[2], a[1])); offkm += da / 1000
            pts += seg
            if db > 25: pts.append((b[2], b[1])); offkm += db / 1000
            for u, v in zip(seg, seg[1:]): used.add((u, v)); used.add((v, u))
        if line and pts and line[-1] == pts[0]: pts = pts[1:]
        line += pts
    # quitar idas y vueltas cortas por pegarse a la red ("espigas")
    pts = resample(line, 20)
    ele = [elev(la, lo) for lo, la in pts]
    # suavizado ligero
    e = np.array(ele); k = 5
    es = np.convolve(np.pad(e, (k // 2, k // 2), mode='edge'), np.ones(k) / k, mode='valid')
    dist = [0.0]
    for a, b in zip(pts, pts[1:]): dist.append(dist[-1] + hav(a[1], a[0], b[1], b[0]))
    up = dn = 0; ref = es[0]
    for v in es[1:]:
        if v - ref > 8: up += v - ref; ref = v
        elif ref - v > 8: dn += ref - v; ref = v
    total_len = dist[-1]
    return dict(key=key, pid=pid, wps=wps, pts=pts, ele=[round(float(x), 1) for x in es], dist=dist,
                up=up, dn=dn, length=total_len, offkm=offkm, modo=s['modo'], conf=s['conf'], nota=s['nota'])

def contours(r):
    lons = [p[0] for p in r['pts']]; lats = [p[1] for p in r['pts']]
    clat = (min(lats) + max(lats)) / 2
    mlat = max(0.012, (max(lats) - min(lats)) * 0.18); mlon = max(0.016, (max(lons) - min(lons)) * 0.18)
    lat0, lat1 = min(lats) - mlat, max(lats) + mlat; lon0, lon1 = min(lons) - mlon, max(lons) + mlon
    span_km = max((lat1 - lat0) * 111, (lon1 - lon0) * 111 * math.cos(math.radians(clat)))
    z = 13 if span_km < 14 else 12
    g, X0, Y0 = dem_grid(lat0, lon0, lat1, lon1, z)
    from scipy.ndimage import gaussian_filter
    from skimage.measure import find_contours
    gs = gaussian_filter(g, 1.0)
    rng = gs.max() - gs.min()
    step = next(s for s in (10, 20, 25, 50, 100, 200) if rng / s <= 28)
    feats = []
    tol = 0.00012 if z == 13 else 0.0002
    for lv in np.arange(math.ceil(gs.min() / step) * step, gs.max(), step):
        lines = []
        for c in find_contours(gs, lv):
            if len(c) < 6: continue
            ll = [unmerc(X0 + x + .5, Y0 + y + .5, z) for y, x in c]
            ls = LineString([(lo, la) for la, lo in ll]).simplify(tol)
            if ls.length < 0.002: continue
            lines.append([[round(x, 5), round(y, 5)] for x, y in ls.coords])
        if lines:
            feats.append({'type': 'Feature', 'properties': {'ele': int(lv), 'maestra': int(lv) % (step * 5) == 0},
                          'geometry': {'type': 'MultiLineString', 'coordinates': lines}})
    return {'type': 'FeatureCollection', 'properties': {'equidistancia': step, 'bbox': [round(lon0, 5), round(lat0, 5), round(lon1, 5), round(lat1, 5)],
            'fuente': 'AWS Terrain Tiles (Terrarium), SRTM/IGN y otras fuentes, ~%d m/píxel' % (20 if z == 13 else 38)}, 'features': feats}

LEVELS = ['esquematica', 'baja', 'media', 'alta']
def write(r, asc):
    pid, key = r['pid'], r['key']
    idx = int(key.rsplit('-', 1)[1])
    rid = f'{pid}-{idx + 1}'
    iv = r['modo'] == 'ida-vuelta'
    dplus = r['up'] * (2 if iv else 1) if not iv else r['up'] + r['dn']
    if iv: dplus = r['up'] + r['dn']  # ida: subida; vuelta (inversa): lo bajado en la ida
    lenkm = r['length'] * (2 if iv else 1) / 1000
    # confianza
    conf = LEVELS.index(r['conf'])
    motivos = []
    pdf_d = asc.get('desnivel')
    if pdf_d:
        ratio = dplus / pdf_d
        if ratio < 0.7 or ratio > 1.4:
            conf -= 1; motivos.append(f'el desnivel calculado ({dplus:.0f} m) se aparta del PDF ({pdf_d} m)')
    offfrac = r['offkm'] * 1000 / max(r['length'], 1)
    if offfrac > 0.25:
        conf -= 1; motivos.append(f'{r["offkm"]:.1f} km sin senda en los mapas (trazado en línea recta)')
    conf = LEVELS[max(0, conf)]
    feats = [{'type': 'Feature', 'properties': {'tipo': 'recorrido', 'idaYVuelta': iv},
              'geometry': {'type': 'LineString', 'coordinates': [[round(p[0], 6), round(p[1], 6), e] for p, e in zip(r['pts'], r['ele'])]}}]
    for n, la, lo, t in r['wps']:
        tt = {'via': 'paso', 'lago': 'paso'}.get(t, t)
        if any(f['properties'].get('nombre') == n for f in feats[1:]): continue
        feats.append({'type': 'Feature', 'properties': {'nombre': n, 'tipo': tt, 'ele': round(elev(la, lo))},
                      'geometry': {'type': 'Point', 'coordinates': [round(lo, 6), round(la, 6)]}})
    km = [round(d / 1000, 3) for d in r['dist']]
    gj = {'type': 'FeatureCollection',
          'properties': {'id': rid, 'pico': pid, 'ruta': asc.get('nombre'), 'calidad': 'aproximado' if conf in ('alta', 'media') else 'esquematico',
                         'confianza': conf, 'motivosConfianza': motivos, 'idaYVuelta': iv,
                         'distanciaKm': round(lenkm, 1), 'desnivelCalculado': round(dplus), 'desnivelPDF': pdf_d,
                         'altMin': round(min(r['ele'])), 'altMax': round(max(r['ele'])),
                         'kmSinSenda': round(r['offkm'] * (2 if iv else 1), 2), 'nota': r['nota'],
                         'perfil': {'km': km[::max(1, len(km) // 300)], 'ele': [round(x) for x in r['ele']][::max(1, len(km) // 300)]},
                         'fuente': 'Reconstruido a partir del texto del PDF sobre la red de caminos de OpenStreetMap (vía Overture Maps) y relieve AWS Terrain Tiles. No es un track GPS.',
                         'generado': datetime.date.today().isoformat()},
          'features': feats}
    os.makedirs(f'{OUT}/rutas', exist_ok=True)
    json.dump(gj, open(f'{OUT}/rutas/{rid}.geojson', 'w'), ensure_ascii=False, separators=(',', ':'))
    # GPX
    def esc(s): return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    pts = list(zip(r['pts'], r['ele']))
    if iv: pts = pts + pts[::-1][1:]
    g = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<gpx version="1.1" creator="Techos de España (recorrido aproximado)" xmlns="http://www.topografix.com/GPX/1/1">',
         f'<metadata><name>{esc(asc.get("nombre"))}</name><desc>Recorrido aproximado, no es un track GPS. Confianza: {conf}.</desc></metadata>']
    for n, la, lo, t in r['wps']:
        g.append(f'<wpt lat="{la:.6f}" lon="{lo:.6f}"><name>{esc(n)}</name><type>{t}</type></wpt>')
    g.append(f'<trk><name>{esc(asc.get("nombre"))}</name><trkseg>')
    g += [f'<trkpt lat="{p[1]:.6f}" lon="{p[0]:.6f}"><ele>{e:.0f}</ele></trkpt>' for p, e in pts]
    g.append('</trkseg></trk></gpx>')
    open(f'{OUT}/rutas/{rid}.gpx', 'w').write('\n'.join(g))
    rel = contours(r)
    json.dump(rel, open(f'{OUT}/rutas/{rid}-relieve.geojson', 'w'), ensure_ascii=False, separators=(',', ':'))
    return rid, gj['properties']

if __name__ == '__main__':
    res = {}
    if os.path.exists(f'{OUT}/resumen.json'): res = json.load(open(f'{OUT}/resumen.json'))
    for key in (KEYS or list(S)):
        pid, idx = key.rsplit('-', 1)
        asc = PICOS[pid]['rutas'][int(idx)]
        try:
            r = route(key)
            rid, pr = write(r, asc)
            res[key] = pr
            print(f"{rid:30s} {pr['confianza']:11s} {pr['distanciaKm']:5.1f}km D+{pr['desnivelCalculado']:5d} (PDF {pr['desnivelPDF']}) sin senda {pr['kmSinSenda']}km {'; '.join(pr['motivosConfianza'])}", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FALLO', key, e)
    json.dump(res, open(f'{OUT}/resumen.json', 'w'), ensure_ascii=False, indent=1)
