"""Gives each state one colour for its whole life. Usage: python build_colours.py <base.geojson> <records.geojson> <frames.json> <out.json>
States that never reach the seven countries get -1 (neutral grey). The rest are coloured largest first, each taking the
colour that clashes least with neighbours it shares a frame with. Colours carry no meaning.
States that exist only as curated records are coloured afterwards, so adding one never changes the others."""
import json, sys
from collections import defaultdict
from shapely.geometry import shape
from shapely import STRtree
N = 12
src, curated, frames, out = sys.argv[1:5]
G = [(f['properties'], shape(f['geometry']).simplify(0.1)) for f in json.load(open(src, encoding='utf-8'))['features']
     if f['properties']['type'] == 'POLITY' and not f['properties']['aggregate']]
hot = {p['polity'] for p, _ in G if p['region']}
size, near = defaultdict(float), defaultdict(lambda: defaultdict(float))
for fr in json.load(open(frames, encoding='utf-8'))['frames']:
    y = fr['data_year']; S = [(p, g) for p, g in G if p['from'] <= y <= p['to'] and p['polity'] in hot]
    for p, _ in S: size[p['polity']] += p['km2']
    if len(S) < 2: continue
    t = STRtree([g for _, g in S])
    for i, j in t.query([g for _, g in S], predicate='dwithin', distance=1.0).T:
        a, b = S[i][0], S[j][0]
        if a['polity'] != b['polity']: near[a['polity']][b['polity']] += 1
col, used = {}, [0] * N
def paint(size, near):
    for s in sorted(size, key=lambda k: (-size[k], k)):
        if s in col: continue
        cost = [0.0] * N
        for o, w in near[s].items():
            if col.get(o, -1) >= 0: cost[col[o]] += w
        c = min(range(N), key=lambda k: (cost[k], used[k], k)); col[s] = c; used[c] += 1
paint(size, near)
for p, _ in G: col.setdefault(p['polity'], -1)
# Curated records next: only states with a colour of their own (not a tint or stripes) need one.
C = [(f['properties'], shape(f['geometry']).simplify(0.05)) for f in json.load(open(curated, encoding='utf-8'))['features'] if f['geometry']]
extra, beside = defaultdict(float), defaultdict(lambda: defaultdict(float))
own = [(p, g) for p, g in C if p.get('control') not in ('subordinate', 'contested') and 'colour' not in p]
for p, g in own:
    if p['polity'] in col: continue
    extra[p['polity']] = max(extra[p['polity']], p['km2']); z = g.buffer(1.0)
    for q, h in G + own:
        years = min(p['to'], q['to']) - max(p['from'], q['from']) + 1
        if q['polity'] != p['polity'] and years > 0 and z.intersects(h): beside[p['polity']][q['polity']] += years
        if q['polity'] != p['polity'] and years > 0 and z.intersects(h) and q['polity'] not in col: beside[q['polity']][p['polity']] += years
paint(extra, beside)
clash = sum(1 for s in near for o in near[s] if s < o and col[s] == col[o])
json.dump(dict(sorted(col.items())), open(out, 'w', encoding='utf-8'), indent=0)
print(len(size), 'coloured,', len(extra), 'added from records,', sum(v < 0 for v in col.values()), 'neutral,', clash, 'neighbouring pairs share a colour')
