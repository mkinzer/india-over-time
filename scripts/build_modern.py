"""Today's borders and India's main cities, for the optional overlay. All from Natural Earth (public domain).
Usage: python build_modern.py <ne_10m_admin_0_boundary_lines_land.geojson> <ne_10m_admin_1_states_provinces.geojson>
       <ne_10m_populated_places_simple.geojson> <modern.geojson> <cities.geojson>
Lines follow who holds the ground. Natural Earth's disputed lines and lines of control keep kind = disputed and are dashed.
State lines are drawn for India and Pakistan only."""
import json, sys
from itertools import combinations
from shapely import line_merge, make_valid, set_precision
from shapely.geometry import box, mapping, shape
from shapely.ops import unary_union
sys.stdout.reconfigure(encoding='utf-8')
land, adm, pop, out, cities = sys.argv[1:6]; CLIP = box(56, 3, 101, 42)
load = lambda p: json.load(open(p, encoding='utf-8'))['features']; low = lambda f: {k.lower(): v for k, v in f['properties'].items()}
def lines(g): return unary_union([q for q in getattr(g, 'geoms', [g]) if 'Line' in q.geom_type])
def save(path, F): json.dump(dict(type='FeatureCollection', features=[dict(type='Feature', properties=p, geometry=mapping(g)) for p, g in F]),
                             open(path, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
kinds = dict(country=[], disputed=[], state=[])
for f in load(land):
    g = shape(f['geometry']).intersection(CLIP)
    if not g.is_empty: kinds['country' if low(f)['featurecla'].startswith('International') else 'disputed'].append(g)
national = unary_union(kinds['country'] + kinds['disputed']).buffer(0.02)
for c in ('India', 'Pakistan'):
    S = [make_valid(shape(f['geometry'])) for f in load(adm) if low(f)['admin'] == c]
    kinds['state'] += [lines(a.intersection(b)) for a, b in combinations(S, 2) if a.intersects(b)]
kinds['state'] = [unary_union(kinds['state']).difference(national)]
F = []
for k, gs in kinds.items():
    m = lines(unary_union(gs)); m = line_merge(m) if m.geom_type == 'MultiLineString' else m
    F.append((dict(kind=k), set_precision(m.simplify(0.01), 0.001)))
save(out, F)
WANT = """Delhi Mumbai Kolkata Chennai Bengaluru Hyderabad Ahmedabad Pune Surat Jaipur Lucknow Kanpur Nagpur Indore Bhopal Patna
Vadodara Ludhiana Agra Varanasi Kochi Visakhapatnam Coimbatore Guwahati Srinagar Bhubaneshwar Amritsar Thiruvananthapuram Ranchi Raipur""".split()
ALSO = dict(Bangalore='Bengaluru', Vishakhapatnam='Visakhapatnam', Bhubaneswar='Bhubaneshwar')
got = {}
for f in load(pop):
    p = low(f)
    if p['adm0name'] != 'India': continue
    n = ALSO.get(p['name'], p['name'])
    if n == 'New Delhi': continue
    if n in WANT and p['pop_max'] > got.get(n, (0,))[0]: got[n] = (p['pop_max'], shape(f['geometry']))
save(cities, [(dict(name='Bhubaneswar' if n == 'Bhubaneshwar' else n, pop=got[n][0]), set_precision(got[n][1], 0.001)) for n in sorted(got, key=lambda n: -got[n][0])])
print({k: len(v) for k, v in kinds.items()}, len(got), 'cities; missing:', [n for n in WANT if n not in got])
