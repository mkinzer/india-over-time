"""Builds the princely states as curated records and checks them against the 1914 atlas.
Usage: python build_princely.py <ohm.json> <ohm_bahawalpur.json> <2011_Dist (no extension)> <princely-states-1914.geojson>
       <ne_50m_admin_0_countries.geojson> <records.geojson> <check.csv>
Rewrites only records whose id starts with 'ps-'; anything else in records.geojson is kept."""
import csv, json, os, sys
from collections import defaultdict
from pyproj import Transformer
from shapely import make_valid, maximum_inscribed_circle, set_precision
from shapely.geometry import LineString, MultiPolygon, Polygon, box, mapping, shape
from shapely.ops import polygonize, transform, unary_union
import shp
from princely_states import STATES, W
sys.stdout.reconfigure(encoding='utf-8')
ohm, bwp, dist, atlas, ne, out, check = sys.argv[1:8]
EA = Transformer.from_crs(4326, 6933, always_xy=True).transform
km2 = lambda g: transform(EA, g).area / 1e6
def polys(g, least=0.0):
    p = [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > least]
    return unary_union(p) if p else Polygon()
def relation(e):
    way = lambda inner: [LineString([(p['lon'], p['lat']) for p in m['geometry'] if p]) for m in e['members']
                         if m['type'] == 'way' and len(m.get('geometry', [])) > 1 and (m.get('role') == 'inner') == inner]
    area = lambda ls: unary_union(list(polygonize(unary_union(ls)))) if ls else Polygon()
    return area(way(False)).difference(area(way(True)))
need = {p[4:] for s in STATES for p in s['parts'] if p.startswith('ohm:')}
O = {str(e['id']): relation(e) for e in json.load(open(ohm, encoding='utf-8'))['elements'] if str(e['id']) in need}
b = [e for e in json.load(open(bwp, encoding='utf-8'))['elements'] if e['type'] == 'relation']
O['bahawalpur'] = max((relation(e) for e in b), key=lambda g: g.area)
D, ST = {}, defaultdict(list)
for r, rings in zip(shp.dbf(dist + '.dbf'), shp.shp(dist + '.shp')):
    g = Polygon()
    for ring in rings: g = g.symmetric_difference(make_valid(Polygon(ring).simplify(0.002)))
    D[r['ST_NM'], r['DISTRICT']] = g; ST[r['ST_NM']].append(g)
ATLAS = make_valid(shape(json.load(open(atlas, encoding='utf-8'))['features'][0]['geometry']))
near = [f for f in json.load(open(ne, encoding='utf-8'))['features'] if shape(f['geometry']).intersects(box(56, 3, 101, 42))]
PK = make_valid(shape(next(f for f in near if f['properties']['ADMIN'] == 'Pakistan')['geometry']))
state = lambda *n: unary_union([unary_union(ST[k]) for k in n])
# Boxes keep out slivers beside Hyderabad and Mysore, and the strip along 80 E that the atlas's binding hides.
GROUP = dict(deccan=state('Maharashtra', 'Karnataka').intersection(box(73, 15.6, 76.0, 18.6)), central=state('Madhya Pradesh', 'Uttar Pradesh').intersection(box(73, 23.6, 82, 27)),
    kathiawar=state('Gujarat').intersection(box(68, 20, 72.0, 23.3)), gujarat=state('Gujarat').intersection(box(72.0, 20, 75, 25)),
    orissa=state('Odisha', 'Jharkhand').intersection(box(82, 19.5, 88, 24)), chhattisgarh=state('Chhattisgarh'), frontier=PK.intersection(box(71, 34.4, 73.6, 37)))
def part(p):
    kind, v = p.split(':', 1)
    if kind == 'ohm': return O[v]
    st, ds = v.split('/'); return unary_union([D[st, d] for d in ds.split(',')]).buffer(0.004)
named = {}
for s in STATES:
    named[id(s)] = polys(make_valid(unary_union([part(p) for p in s['parts'] if not p.startswith('rest:')])))
for s in STATES:
    if s['minus']: named[id(s)] = named[id(s)].difference(next(named[id(o)] for o in STATES if o['polity'] == s['minus']))
taken = unary_union([named[id(s)] for s in STATES if s['to'] >= 1914]); left = ATLAS.difference(taken)
left = polys(left.buffer(-0.07).buffer(0.07), 0.06)      # drop slivers where two tracings of one border disagree
F, rows = [], []
for s in STATES:
    g = named[id(s)]
    for p in s['parts']:
        if p.startswith('rest:'): g = g.union(polys(left.intersection(GROUP[p[5:]]), 0.03))
    if s['polity'] == 'kashmir-and-jammu' and s['to'] == 1934: g = unary_union([Polygon(q.exterior) for q in getattr(g, 'geoms', [g])])   # the source outline leaves out Gilgit, which was leased from 1935
    g = polys(make_valid(set_precision(g.simplify(0.01), 0.001)), 0.0004)
    kinds = sorted({p.split(':')[0] for p in s['parts']}); a = km2(g)
    if s['to'] >= 1914 and s['frm'] < 1914:   # the atlas shows 1914
        rows.append(dict(state=s['name'], sq_km=round(a), expected_sq_km_unverified=s['area'] or '', ratio=round(a / s['area'], 2) if s['area'] else '',
                         inside_1914_atlas_pct=round(100 * km2(g.intersection(ATLAS)) / a), built_from='+'.join(kinds)))
    src = {'ohm': 'Outline: OpenHistoricalMap (CC0)', 'dist': 'Outline: 2011 districts, DataMeet (CC BY)', 'rest': 'Outline: Joppen, Historical Atlas of India, 1914, plate 33'}
    big = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); c = maximum_inscribed_circle(big, tolerance=0.02); x, y = c.coords[0]
    first = max(s['frm'], 1854 if s['polity'] == 'hyderabad-state' and s['to'] == 1947 else 0)
    pieces = [(first, s['to'])]
    if s['polity'] == 'hyderabad-state' and s['to'] == 1947: pieces.insert(0, (1798, 1803))
    span = (min(o['frm'] for o in STATES if o['polity'] == s['polity']), max(o['to'] for o in STATES if o['polity'] == s['polity']))
    for lo, hi in pieces:
        for a0, a1, lord in ((lo, min(hi, 1858), 'british-east-india-company'), (max(lo, 1859), hi, 'british-raj')):
            if a0 > a1: continue
            F.append(dict(type='Feature', properties=dict(id=f"ps-{s['polity']}_{a0}", polity=s['polity'], name=s['name'], **{'from': a0, 'to': a1},
                control='subordinate', overlord=lord, edge='line' if a0 >= 1859 else 'narrow', confidence='well-documented' if kinds == ['ohm'] else 'reconstructed',
                dateNote=s['note'], summary=s['summary'], sources=[W + s['page']] + s['src'] + [src[k] for k in kinds], status='draft',
                spanFrom=span[0], spanTo=span[1], region=True, km2=round(a), label=[round(x, 2), round(y, 2), round(c.length, 2)]), geometry=mapping(g)))
old = json.load(open(out, encoding='utf-8'))['features'] if os.path.exists(out) else []
F = [f for f in old if not f['properties']['id'].startswith('ps-')] + F
json.dump(dict(type='FeatureCollection', features=F), open(out, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
w = csv.DictWriter(open(check, 'w', newline='', encoding='utf-8'), rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows: print(*r.values(), sep=' | ')
allp = unary_union([shape(f['geometry']) for f in F if f['properties']['id'].startswith('ps-') and f['properties']['to'] >= 1914])
print('atlas covered by our states: %.1f%%; our land outside the atlas: %.1f%%' % (100 * km2(allp.intersection(ATLAS)) / km2(ATLAS), 100 * km2(allp.difference(ATLAS)) / km2(allp)))
print(len(F), 'records', os.path.getsize(out) // 1024, 'KB')
