"""Gives each state one colour for its whole life. Usage: python build_colours.py <base.geojson> <frames.json> <out.json>
States that never reach the seven countries get -1 (neutral grey). The rest are coloured largest first, each taking the
colour that clashes least with neighbours it shares a frame with. Colours carry no meaning."""
import json, sys
from collections import defaultdict
from shapely.geometry import shape
from shapely import STRtree
N = 12
src, frames, out = sys.argv[1:4]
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
for s in sorted(size, key=lambda k: (-size[k], k)):
    cost = [0.0] * N
    for o, w in near[s].items():
        if o in col: cost[col[o]] += w
    c = min(range(N), key=lambda k: (cost[k], used[k], k)); col[s] = c; used[c] += 1
clash = sum(1 for s in near for o in near[s] if s < o and col[s] == col[o])
for p, _ in G: col.setdefault(p['polity'], -1)
json.dump(dict(sorted(col.items())), open(out, 'w', encoding='utf-8'), indent=0)
print(len(size), 'coloured,', len(col) - len(size), 'neutral,', clash, 'neighbouring pairs share a colour')
