"""Clips Cliopatria to the map area and slims it for the web.
Usage: python build_base.py <cliopatria.geojson> <ne_50m_admin_0_countries.geojson> <out.geojson> [--box W,S,E,N] [--last YEAR]
Changes from the original: spatial clip; records ending before 600 BCE or starting after the last year dropped;
geometry simplified (0.02 deg, topology of shared borders not preserved) and rounded to 3 decimals; ids and helper
fields added. Helper fields: spanFrom/spanTo = the unbroken run of years the polity has in the full dataset;
region = the shape covers over 500 sq km of the seven countries; label = [lon, lat, radius in degrees]; km2 = clipped area."""
import argparse, json, re, unicodedata
from collections import defaultdict
from shapely import make_valid, maximum_inscribed_circle, set_precision
from shapely.geometry import box, mapping, shape
from shapely.ops import transform, unary_union
from pyproj import Transformer
from region import region_shape

a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('ne'); a.add_argument('out')
a.add_argument('--box', default='56,3,101,42'); a.add_argument('--last', type=int, default=1947); a = a.parse_args()
B = tuple(float(v) for v in a.box.split(',')); CLIP = box(*B)
VIEW = box(B[0] + 4, B[1] + 2, B[2] - 3, B[3] - 2.5)   # keeps labels out of the faded rim
EA = Transformer.from_crs(4326, 6933, always_xy=True).transform
REGION = region_shape(a.ne)
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')

def polys(g):
    parts = [p for p in getattr(g, 'geoms', [g]) if p.geom_type in ('Polygon', 'MultiPolygon')]
    return unary_union(parts) if parts else None

def touches(c, b=B):
    """Cheap bounding-box test on raw coordinates, so most of the world is never turned into shapes."""
    xs, ys = [], []
    for poly in c:
        for x, y in poly[0]: xs.append(x); ys.append(y)
    return min(xs) <= b[2] and max(xs) >= b[0] and min(ys) <= b[3] and max(ys) >= b[1]

raw = json.load(open(a.src, encoding='utf-8'))['features']
years = defaultdict(list)
for f in raw: years[f['properties']['Name']].append((f['properties']['FromYear'], f['properties']['ToYear']))
runs = {}
for n, ys in years.items():
    out = []
    for lo, hi in sorted(ys):
        if out and lo <= out[-1][1] + (2 if out[-1][1] == -1 else 1): out[-1][1] = max(out[-1][1], hi)
        else: out.append([lo, hi])
    runs[n] = out

F = []
for f in raw:
    p, g = f['properties'], f['geometry']
    if p['ToYear'] < -600 or p['FromYear'] > a.last: continue
    if not touches([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']): continue
    s = polys(make_valid(make_valid(shape(g)).intersection(CLIP).simplify(0.02)))
    if s is None or s.is_empty: continue
    s = polys(set_precision(s, 0.001))
    if s is None or s.is_empty: continue
    e = transform(EA, s); n = p['Name']; vis = polys(s.intersection(VIEW)); label = None
    if vis is not None and not vis.is_empty:
        big = max(getattr(vis, 'geoms', [vis]), key=lambda q: q.area)
        c = maximum_inscribed_circle(big, tolerance=0.05); (x, y), r = c.coords[0], c.length
        label = [round(x, 2), round(y, 2), round(r, 2)]
    span = next(r for r in runs[n] if r[0] <= p['FromYear'] <= r[1]); m = mapping(s)
    rnd = lambda c: [rnd(x) for x in c] if isinstance(c[0], (list, tuple)) else [round(c[0], 3), round(c[1], 3)]
    F.append(dict(type='Feature', properties=dict(id=f"{slug(n)}_{p['FromYear']}", polity=slug(n), name=n,
        **{'from': p['FromYear'], 'to': p['ToYear']}, type=p['Type'], aggregate=n.startswith('('), memberOf=p['MemberOf'] or None,
        wikipedia=p['Wikipedia'] or None, wikidata=p['Wikidata'] or None, spanFrom=span[0], spanTo=span[1],
        region=e.intersection(REGION).area > 5e8, km2=round(e.area / 1e6), label=label),
        geometry=dict(type=m['type'], coordinates=rnd(m['coordinates']))))
json.dump(dict(type='FeatureCollection', name='cliopatria_south_asia', features=F), open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(F), 'records', len({f['properties']['polity'] for f in F}), 'names')
