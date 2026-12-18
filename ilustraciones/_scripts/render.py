"""Minimalist line drawing of a peak from real DEM: visible ridge silhouettes + perspective contours."""
import math
import numpy as np
from dem import DEM

R_EARTH = 6371000.0
K_REFR = 0.87


class Scene:
    def __init__(self, lat, lon, radius_km=24):
        self.lat, self.lon = lat, lon
        self.dem = DEM(lat, lon, radius_km, 12)
        self.mid = DEM(lat, lon, 9, 13)
        self.fine = DEM(lat, lon, 3.5, 14)
        self.kx = 111320 * math.cos(math.radians(lat))
        self.ky = 110540
        self.radius = radius_km * 1000
        xs = np.linspace(-250, 250, 41)
        X, Y = np.meshgrid(xs, xs)
        E = self.h(X, Y)
        i = np.unravel_index(np.argmax(E), E.shape)
        self.sx, self.sy, self.sh = float(X[i]), float(Y[i]), float(E[i])

    def h(self, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float)
        lon = self.lon + x / self.kx; lat = self.lat + y / self.ky
        d = np.hypot(x, y)
        out = self.dem.sample(lon, lat)
        m = d < 8500
        if np.any(m):
            mv = self.mid.sample(lon, lat)
            out = np.where(m & ~np.isnan(mv), mv, out)
        m = d < 3200
        if np.any(m):
            fv = self.fine.sample(lon, lat)
            out = np.where(m & ~np.isnan(fv), fv, out)
        return np.nan_to_num(out, nan=0.0)


class View:
    """Camera looking at the summit from bearing az (viewer->summit), distance D,
    placed so the summit is seen `elev` deg above horizontal.
    Terrain closer than cut*D is removed (cutaway foreground)."""

    def __init__(self, sc, az, D, elev=7.0, cut=0.45, fov=40, ncol=600, nsamp=700):
        self.sc, self.az, self.D, self.fov = sc, az, D, fov
        a = self.a = math.radians(az)
        self.vx = sc.sx - D * math.sin(a)
        self.vy = sc.sy - D * math.cos(a)
        ground = float(sc.h(self.vx, self.vy))
        self.vh = max(sc.sh - D * math.tan(math.radians(elev)), ground + 30)
        self.cols = np.radians(np.linspace(-fov / 2, fov / 2, ncol))
        self.r = np.geomspace(max(60, cut * D), D + 22000, nsamp)
        th = a + self.cols
        X = self.vx + np.outer(np.sin(th), self.r)
        Y = self.vy + np.outer(np.cos(th), self.r)
        self.H = sc.h(X, Y)
        self.ang = np.arctan2(self.H - self.vh - self.drop(self.r), self.r)
        dist_c = np.hypot(X - sc.sx, Y - sc.sy)
        self.ang = np.where(dist_c > sc.radius * 0.97, -1.0, self.ang)
        self.run = np.maximum.accumulate(self.ang, axis=1)
        self.sky = self.ang.max(axis=1)
        self.sa = float(self.elev_of(sc.sh, D))

    @staticmethod
    def drop(r):
        return r ** 2 / (2 * R_EARTH) * K_REFR

    def elev_of(self, z, dist):
        return np.arctan2(z - self.vh - self.drop(dist), dist)

    def score(self):
        n = len(self.cols); c = n // 2
        if self.sky[c] - self.sa > math.radians(0.25):
            return -99, {}
        w = max(3, n // 60)
        side = np.concatenate([self.sky[:c - w], self.sky[c + w + 1:]])
        margin = math.degrees(self.sa - side.max())
        relief = math.degrees(self.sa - np.percentile(self.sky, 15))
        return margin * 2 + relief, dict(margin=round(margin, 2), relief=round(relief, 2))


def silhouettes(v, gap=0.035):
    ang, r = v.ang, v.r
    ncol, ns = ang.shape
    prev = np.concatenate([np.full((ncol, 1), -9.0), v.run[:, :-1]], axis=1)
    visible = ang >= prev
    out = []
    for c in range(ncol):
        a = ang[c]; pts = []
        for i in np.where(visible[c])[0]:
            if i + 1 >= ns or a[i + 1] >= a[i]:
                continue
            nxt = np.where(a[i + 1:] > a[i])[0]
            if len(nxt) == 0:
                strength = 9.0
            else:
                strength = r[i + 1 + nxt[0]] / r[i] - 1
                if strength < gap:
                    continue
            pts.append((i, strength))
        out.append(pts)
    return out


def link(v, sil, xproj, yproj, tol_px=3.5, tol_r=0.18):
    lines, active = [], []
    for c in range(len(v.cols)):
        cand = [(xproj[c], yproj(v.ang[c, i]), v.r[i], s) for i, s in sil[c]]
        used = set(); new_active = []
        for L in active:
            best, bd = None, 1e9
            lx, ly = L['pts'][-1]; lr = L['r'][-1]
            for k, (x, y, rr, s) in enumerate(cand):
                if k in used:
                    continue
                dr = abs(math.log(rr / lr)); dy = abs(y - ly)
                if dy < tol_px and dr < tol_r and dy + 20 * dr < bd:
                    bd, best = dy + 20 * dr, k
            if best is not None:
                used.add(best); x, y, rr, s = cand[best]
                L['pts'].append((x, y)); L['r'].append(rr); L['s'].append(s)
                new_active.append(L)
            else:
                lines.append(L)
        for k, (x, y, rr, s) in enumerate(cand):
            if k not in used:
                new_active.append({'pts': [(x, y)], 'r': [rr], 's': [s]})
        active = new_active
    return lines + active


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    p = np.asarray(pts); a, b = p[0], p[-1]; ab = b - a
    n = np.hypot(*ab) or 1e-9
    d = np.abs(ab[0] * (p[:, 1] - a[1]) - ab[1] * (p[:, 0] - a[0])) / n
    i = int(np.argmax(d))
    if d[i] > eps:
        return rdp(pts[:i + 1], eps)[:-1] + rdp(pts[i:], eps)
    return [pts[0], pts[-1]]


def best_view(sc, azs=None, Ds=None):
    best = (-1e9, None)
    azs = azs if azs is not None else range(0, 360, 15)
    Ds = Ds or [4000, 6500, 10000]
    for az in azs:
        for D in Ds:
            v = View(sc, az, D, ncol=90, nsamp=300)
            s, info = v.score()
            if s > best[0]:
                best = (s, (az, D, info))
    return best


def nice_step(x):
    for s in (10, 20, 25, 50, 100, 200):
        if x <= s * 1.2:
            return s
    return 250


def render(sc, az, D, W=600, Hgt=300, top=24, elev=7.0):
    v = View(sc, az, D, elev=elev)
    s_fov = W / (2 * math.tan(math.radians(v.fov / 2)))
    n = len(v.cols)
    v_sum = math.tan(max(v.sa, float(v.sky[n // 2])))
    cen = slice(n // 4, 3 * n // 4)
    cen2 = slice(int(n * 0.15), int(n * 0.85))
    v_lowc = math.tan(float(np.min(v.sky[cen2])))
    v_bot = max(math.tan(float(np.min(v.ang[cen, 0]))), v_sum - (v_sum - v_lowc) / 0.5)
    sv = (Hgt - top) / max(v_sum - v_bot, 1e-6)
    s = max(s_fov, sv / 2.0)
    E = sv / s
    if E < 1:
        E = 1.0; sv = s
    xproj = W / 2 + np.tan(v.cols) * s
    inside = (xproj >= 0) & (xproj <= W)
    v_top = max(v_sum, math.tan(float(v.sky[inside].max()))) if inside.any() else v_sum
    if v_top > v_sum:
        sv = (Hgt - top) / max(v_top - v_bot, 1e-6)
        E = sv / s
        if E < 1:
            s = sv; E = 1.0
            xproj = W / 2 + np.tan(v.cols) * s
        top = top + (v_top - v_sum) * sv
    def yproj(a):
        return top + (v_sum - np.tan(a)) * sv

    paths = []
    for L in link(v, silhouettes(v), xproj, yproj):
        if len(L['pts']) < 6:
            continue
        sky = np.median(L['s']) > 5
        segs, cur = [], []
        for (x, y) in L['pts']:
            if y <= Hgt + 0.5:
                cur.append((x, min(y, Hgt)))
            else:
                if len(cur) > 1: segs.append(cur)
                cur = []
        if len(cur) > 1: segs.append(cur)
        for seg in segs:
            if len(seg) < 6:
                continue
            paths.append(dict(kind='sky' if sky else 'ridge', pts=rdp(seg, 0.35), r=float(np.median(L['r']))))
    base = sc.sh - (v_sum - v_bot) * D * 1.05
    step = nice_step((sc.sh - base) / 16)
    for ln, lev in contours3d(v, step, s, sv, top, v_sum, W, base):
        ln = [(x, y) for x, y in ln if y <= Hgt]
        if len(ln) > 4:
            t = (lev - base) / max(sc.sh - base, 1)
            paths.append(dict(kind='contour', pts=rdp(ln, 0.4), t=t))
    vlat = sc.lat + v.vy / sc.ky; vlon = sc.lon + v.vx / sc.kx
    return paths, dict(step=step, E=E, viewer=(vlat, vlon, v.vh), score=v.score())


def contours3d(v, step, s, sv, top, v_sum, W, base):
    from skimage import measure
    sc = v.sc
    Rc = max(2200.0, min(0.65 * v.D, 7500.0))
    n = 280
    g = np.linspace(-Rc, Rc, n)
    X, Y = np.meshgrid(sc.sx + g, sc.sy + g)
    Z = sc.h(X, Y)
    ncol = len(v.cols)
    out = []
    lo = math.ceil(max(Z.min(), base) / step) * step
    for lev in np.arange(lo, Z.max(), step):
        for cnt in measure.find_contours(Z, lev):
            px = sc.sx + np.interp(cnt[:, 1], np.arange(n), g)
            py = sc.sy + np.interp(cnt[:, 0], np.arange(n), g)
            dx, dy = px - v.vx, py - v.vy
            dist = np.hypot(dx, dy)
            b = (np.arctan2(dx, dy) - v.a + np.pi) % (2 * np.pi) - np.pi
            el = v.elev_of(lev, dist)
            ci = np.clip(np.round((b - v.cols[0]) / (v.cols[-1] - v.cols[0]) * (ncol - 1)).astype(int), 0, ncol - 1)
            ri = np.searchsorted(v.r, dist * 0.985) - 1
            ok = (np.abs(b) < math.radians(v.fov / 2)) & (ri >= 0)
            ri = np.clip(ri, 0, len(v.r) - 1)
            ok &= el >= v.run[ci, ri] - 0.0004
            ok &= dist > v.r[0]
            xs = W / 2 + np.tan(b) * s
            ys = top + (v_sum - np.tan(el)) * sv
            cur = []
            for k in range(len(cnt)):
                if ok[k]:
                    cur.append((float(xs[k]), float(ys[k])))
                else:
                    if len(cur) > 4: out.append((cur, lev))
                    cur = []
            if len(cur) > 4: out.append((cur, lev))
    return out


def svg(paths, W=600, H=300):
    def d(pts):
        return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">']
    o.append('<g class="curvas" stroke-width="0.6">')
    for p in paths:
        if p['kind'] == 'contour':
            op = 0.18 + 0.4 * min(max(p['t'], 0), 1)
            o.append(f'<path d="{d(p["pts"])}" opacity="{op:.2f}"/>')
    o.append('</g>')
    ridges = [p for p in paths if p['kind'] == 'ridge']
    if ridges:
        rs = np.log([p['r'] for p in ridges]); r0, r1 = rs.min(), rs.max() + 1e-6
        o.append('<g class="crestas">')
        for p, lr in sorted(zip(ridges, rs), key=lambda t: -t[1]):
            t = (lr - r0) / (r1 - r0)
            o.append(f'<path d="{d(p["pts"])}" stroke-width="{1.5 - 0.8 * t:.2f}" opacity="{1 - 0.5 * t:.2f}"/>')
        o.append('</g>')
    o.append('<g class="silueta" stroke-width="2">')
    for p in paths:
        if p['kind'] == 'sky':
            o.append(f'<path d="{d(p["pts"])}"/>')
    o.append('</g></svg>')
    return '\n'.join(o)
