"""Works out soft edges in kilometres, once, so the browser only draws them.
Usage: python build_bands.py <base.geojson> <records.geojson> <land.geojson> <frames.json> <out.json> [--jobs N]
Each record's shape is blurred on a grid in km and divided by the same blur of the land, so frontiers fade and coasts stay
crisp. The result is cut into nested outlines, stacked by the map from faint to full. Fade widths (sigma, km) are design
choices, not estimates of how wide any frontier was: wide 95 before 1200, medium 38 before 1775, narrow 12 before 1875, then a line.
Out: {"<record id>|<edge>": [[step opacity, [[outer ring, hole, ...], ...]], ...]}; a ring is [x0, y0, dx, dy, ...] in 1/200 degree."""
import argparse, json, os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from pyproj import Transformer
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter
import shapely
from shapely.geometry import shape
from shapely.ops import transform

P = '+proj=lcc +lat_1=12.5 +lat_2=33 +lat_0=22.5 +lon_0=80 +datum=WGS84 +units=km'
FWD = Transformer.from_crs(4326, P, always_xy=True).transform; INV = Transformer.from_crs(P, 4326, always_xy=True).transform
SIGMA = dict(wide=95, medium=38, narrow=12, line=5); STEPS = dict(wide=14, medium=10, narrow=5, line=1)
COAST = 40   # km: the source shapes miss the true coast by up to this much
def edge_for(year): return 'wide' if year < 1200 else 'medium' if year < 1775 else 'narrow' if year < 1875 else 'line'

def contour(z, level):
    """Marching squares: closed rings, in grid units, around the cells where z > level. z must be low on its rim."""
    b = z > level; seg = {}
    code = b[:-1, :-1] * 1 + b[:-1, 1:] * 2 + b[1:, 1:] * 4 + b[1:, :-1] * 8
    # Cell sides: 0 top, 1 right, 2 bottom, 3 left. High ground is always on the same hand, so segments chain up.
    T = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)],
         10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    for i, j in zip(*np.nonzero((code > 0) & (code < 15))):
        i, j = int(i), int(j); side = ((0, i, j), (1, i, j + 1), (0, i + 1, j), (1, i, j))
        for s, e in T[int(code[i, j])]: seg[side[s]] = side[e]
    def at(k):
        v, i, j = k; a = z[i, j]; c = z[i + 1, j] if v else z[i, j + 1]; t = float((level - a) / (c - a))
        return (j, i + t) if v else (j + t, i)
    rings = []
    while seg:
        k0, k = seg.popitem(); r = [at(k0)]
        while k != k0: r.append(at(k)); k = seg.pop(k)
        if len(r) > 2: rings.append(r + r[:1])
    return rings

def nest(rings):
    """Puts each hole with the smallest outline around it. Holes run the other way round from outlines."""
    A = [float(np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])) for p in rings]
    if not A: return []
    sign = np.sign(max(A, key=abs)); outer = sorted((i for i in range(len(A)) if A[i] * sign > 0), key=lambda i: abs(A[i]))
    out = {i: [rings[i]] for i in outer}; poly = {i: shapely.make_valid(shapely.Polygon(rings[i])) for i in outer}
    for i in range(len(A)):
        if A[i] * sign > 0: continue
        q = shapely.make_valid(shapely.Polygon(rings[i])).representative_point(); home = next((o for o in outer if poly[o].contains(q)), None)
        if home is not None: out[home].append(rings[i])
    pack = lambda p: [int(v) for v in np.vstack([p[:1], np.diff(p, axis=0)]).ravel()]
    return [[pack(p) for p in out[i]] for i in reversed(outer)]

def one(job):
    key, geom, others, land, edge = job
    g = shapely.from_wkb(geom); sig = min(SIGMA[edge], max(3, .35 * g.area ** .5)); c = max(2.5, sig / 6); pad = 3.5 * sig + COAST + 10
    x0, y0, x1, y1 = g.bounds; xs = np.arange(x0 - pad, x1 + pad, c); ys = np.arange(y0 - pad, y1 + pad, c); XX, YY = np.meshgrid(xs, ys)
    near = shapely.box(xs[0], ys[0], xs[-1], ys[-1])
    on = lambda q: shapely.contains_xy(shapely.make_valid(shapely.from_wkb(q)).intersection(near), XX, YY)
    m, L, rest = on(geom), on(land), on(others) if others else np.zeros(XX.shape, bool)
    # Unclaimed land beside the sea counts as unknown, not as empty, so a state's colour runs out to the real coast.
    shore = distance_transform_edt(L) * c <= COAST if not L.all() else np.zeros(XX.shape, bool)
    known = L & (m | rest | ~shore); mk = (m & known).astype(np.float32)
    if not mk.any(): mk, known = m.astype(np.float32), np.ones(XX.shape, bool)
    blur = lambda a: gaussian_filter(a.astype(np.float32), sig / c, mode='nearest', truncate=3.5)
    den = blur(known); z = np.where(den > 1e-3, blur(mk) / np.maximum(den, 1e-3), 0)
    z[distance_transform_edt(~(m | L)) * c > 25] = 0                 # no need to colour open sea
    z /= max(z.max(), .7) if z.max() < 1 else 1
    z[0] = z[-1] = 0; z[:, 0] = z[:, -1] = 0
    n = STEPS[edge]; out = []; before = 0.0
    levels = [.5] if n == 1 else [(i + .5) / n for i in range(n)]
    for i, lv in enumerate(levels):
        v = min(1, (i + 1) / n); u = v ** .65; show = u * u * (3 - 2 * u)   # gentle at both ends; two neighbours at half strength still nearly fill the frontier
        step = 1.0 if v == 1 else 1 - (1 - show) / (1 - before); before = show; rings = []
        for r in contour(z, lv):
            q = shapely.simplify(shapely.LineString([(xs[0] + a * c, ys[0] + b * c) for a, b in r]), .9 if n == 1 else max(1.2, sig / 14))
            lon, lat = INV(*np.array(q.coords).T); p = np.round(np.column_stack([lon, lat]) * 200).astype(int)
            if len(p) < 4 or abs(np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])) < 60: continue
            rings.append(p)
        if rings: out.append([round(step, 3), nest(rings)])
    return key, out

def main():
    a = argparse.ArgumentParser(); [a.add_argument(k) for k in ('base', 'curated', 'land', 'frames', 'out')]
    a.add_argument('--jobs', type=int, default=max(1, min(4, (os.cpu_count() or 2) - 2))); a = a.parse_args()
    load = lambda p: json.load(open(p, encoding='utf-8'))
    base, cur = load(a.base)['features'], [f for f in load(a.curated)['features'] if f['geometry'] or f['properties'].get('removed')]
    G = {f['properties']['id']: shapely.make_valid(transform(FWD, shape(f['geometry']))) for f in base + cur if f['geometry']}
    land = shapely.to_wkb(transform(FWD, shape(load(a.land)['features'][0]['geometry']))); jobs = {}
    for fr in load(a.frames)['frames']:
        y = fr['data_year']; on = lambda f: f['properties']['from'] <= y <= f['properties']['to']
        fixed = [f['properties'] for f in cur if on(f)]; gone = {p['polity'] for p in fixed}; fixed = [p for p in fixed if not p.get('removed')]
        S = [f['properties'] for f in base if on(f) and not f['properties']['aggregate'] and f['properties']['type'] == 'POLITY' and f['properties']['polity'] not in gone] + fixed
        for p in S:
            e = p.get('edge') or edge_for(y); key = f"{p['id']}|{e}"
            if key in jobs: continue
            other = [G[q['id']] for q in S if q is not p and shapely.dwithin(G[q['id']], G[p['id']], 350)]
            jobs[key] = (key, shapely.to_wkb(G[p['id']]), shapely.to_wkb(shapely.union_all(other)) if other else None, land, e)
    with ProcessPoolExecutor(a.jobs) as ex: out = dict(ex.map(one, sorted(jobs.values(), key=lambda j: j[0]), chunksize=8))
    json.dump(dict(sorted(out.items())), open(a.out, 'w', encoding='utf-8', newline='\n'), separators=(',', ':'))
    print(len(out), 'shapes,', sum(not v for v in out.values()), 'empty,', os.path.getsize(a.out) // 1024, 'KB', [k for k, v in out.items() if not v][:12])
if __name__ == '__main__': main()
