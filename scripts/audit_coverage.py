"""Recomputes data/qa/coverage_by_frame.csv: share of the seven countries assigned to a named polity on each frame.
Usage: python audit_coverage.py <base.geojson> <records.geojson> <ne_50m_admin_0_countries.geojson> <frames.json> <out.csv> [--without-afghanistan]"""
import csv, json, sys
from pyproj import Transformer
from shapely import make_valid
from shapely.geometry import shape
from shapely.ops import transform, unary_union
from region import COUNTRIES, region_shape
base, cur, ne, fr, out = [x for x in sys.argv[1:] if not x.startswith('--')]
names = [c for c in COUNTRIES if not ('--without-afghanistan' in sys.argv and c == 'Afghanistan')]
R = region_shape(ne, names); A = R.area; ea = Transformer.from_crs(4326, 6933, always_xy=True).transform
G, C, gone = [], [], []
for f in json.load(open(base, encoding='utf-8'))['features']:
    p = f['properties']
    if p['type'] != 'POLITY' or p['aggregate']: continue
    i = make_valid(transform(ea, shape(f['geometry']))).intersection(R)
    if not i.is_empty: G.append((p, i))
for f in json.load(open(cur, encoding='utf-8'))['features']:
    p = f['properties']
    if not f['geometry'] and not p.get('removed'): continue
    gone.append(p)
    if f['geometry']: C.append((p, make_valid(transform(ea, shape(f['geometry']))).intersection(R)))
with open(out, 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h); w.writerow(['year', 'named_polities', 'pct_land_assigned', 'largest'])
    for f in json.load(open(fr, encoding='utf-8'))['frames']:
        on = lambda p: p['from'] <= f['data_year'] <= p['to']; fixed = {p['polity'] for p in gone if on(p)}
        S = [(i.area, p['name'], i) for p, i in G if on(p) and p['polity'] not in fixed] + [(i.area, p['name'], i) for p, i in C if on(p)]
        k = sorted([s[:2] for s in S if s[0] >= 5e8], reverse=True)
        w.writerow([f['year'], len(k), round(100 * unary_union([s[2] for s in S]).area / A, 1), '; '.join(f'{m} {100*a/A:.0f}%' for a, m in k[:6])])
print('done')
