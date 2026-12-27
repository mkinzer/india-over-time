"""Land, sea and rivers for the map area, from Natural Earth (public domain).
Usage: python build_physical.py <ne_50m_admin_0_countries.geojson> <ne_50m_rivers_lake_centerlines.geojson> <out_dir>
Land is all countries merged, so no modern border survives."""
import json, sys
from shapely import make_valid, set_precision
from shapely.geometry import box, mapping, shape
from shapely.ops import unary_union
ne, riv, out = sys.argv[1:4]; CLIP = box(56, 3, 101, 42)
load = lambda p: json.load(open(p, encoding='utf-8'))['features']
near = [s for s in (shape(f['geometry']) for f in load(ne)) if s.intersects(CLIP)]
land = set_precision(unary_union([make_valid(s).intersection(CLIP).buffer(0.003) for s in near]).simplify(0.005), 0.001)
def save(name, feats):
    json.dump(dict(type='FeatureCollection', features=[dict(type='Feature', properties=p, geometry=mapping(g)) for p, g in feats]),
              open(f'{out}/{name}.geojson', 'w', encoding='utf-8'), separators=(',', ':'))
save('land', [({}, land)]); save('sea', [({}, set_precision(CLIP.difference(land), 0.001))])
R = []
for f in load(riv):
    if not f['geometry']: continue
    g = shape(f['geometry']).intersection(CLIP)
    if not g.is_empty and f['properties'].get('scalerank', 9) <= 6:
        R.append(({'rank': f['properties']['scalerank']}, set_precision(g.simplify(0.01), 0.001)))
save('rivers', R); print(len(R), 'rivers')
