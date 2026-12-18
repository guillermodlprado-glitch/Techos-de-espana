"""Terrarium DEM tiles (AWS open data, Mapzen/Tilezen) -> elevation sampler."""
import math, os, io, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image

TILES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tiles')
URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'


def lonlat2px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def fetch(z, x, y):
    p = f'{TILES}/{z}_{x}_{y}.npy'
    if os.path.exists(p):
        return np.load(p)
    for i in range(4):
        try:
            data = urllib.request.urlopen(URL.format(z=z, x=x, y=y), timeout=30).read()
            break
        except Exception:
            if i == 3:
                raise
    a = np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).astype(np.float32)
    e = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    e = e.astype(np.float32)
    np.save(p, e)
    return e


class DEM:
    def __init__(self, lat, lon, radius_km, z=12):
        self.z = z
        dlat = radius_km / 111.0
        dlon = radius_km / (111.0 * math.cos(math.radians(lat)))
        x0, y0 = lonlat2px(lon - dlon, lat + dlat, z)
        x1, y1 = lonlat2px(lon + dlon, lat - dlat, z)
        tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
        jobs = [(z, tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)]
        with cf.ThreadPoolExecutor(16) as ex:
            res = list(ex.map(lambda j: fetch(*j), jobs))
        W, H = (tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256
        self.grid = np.zeros((H, W), np.float32)
        for (zz, tx, ty), e in zip(jobs, res):
            if e.max() <= 0 or e.min() < -1000:
                e = np.full_like(e, np.nan)  # missing / broken tile -> fallback to coarser level
            self.grid[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = e
        self.grid = np.maximum(self.grid, 0)  # sea (NaN preserved)
        self.ox, self.oy = tx0 * 256, ty0 * 256

    def sample(self, lon, lat):
        lon = np.asarray(lon); lat = np.asarray(lat)
        n = 256 * 2 ** self.z
        x = (lon + 180) / 360 * n - self.ox
        latr = np.radians(lat)
        y = (1 - np.log(np.tan(latr) + 1 / np.cos(latr)) / np.pi) / 2 * n - self.oy
        H, W = self.grid.shape
        x = np.clip(x - 0.5, 0, W - 1.001); y = np.clip(y - 0.5, 0, H - 1.001)
        x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int)
        fx = x - x0; fy = y - y0
        g = self.grid
        return (g[y0, x0] * (1 - fx) * (1 - fy) + g[y0, x0 + 1] * fx * (1 - fy)
                + g[y0 + 1, x0] * (1 - fx) * fy + g[y0 + 1, x0 + 1] * fx * fy)
