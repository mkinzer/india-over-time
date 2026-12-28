"""Corrections to the base layer and states it lacks, written as curated records (ids start with 'fx-').
Usage: python build_history.py <base.geojson> <records.geojson> <2011_Dist (no extension)> <ne_10m_admin_1_states_provinces.geojson>
       <folder with the Joppen plates 1398.json, 1525.json> <ohm.json>
Run after build_princely.py. Rewrites only 'fx-' records. The base file is never changed: rows are copied, altered and written out
as curated records, and a row that is simply wrong becomes a record with no shape and removed = true.
Outlines are unions of modern districts or tracings from a 1914 school atlas, so they are approximate everywhere."""
import json, os, sys
from collections import defaultdict
import shapely
from pyproj import Transformer
from shapely import make_valid, maximum_inscribed_circle, set_precision
from shapely.geometry import LineString, Point, Polygon, box, mapping, shape
from shapely.ops import polygonize, transform, unary_union
import shp
from build_bands import FWD, INV
from princely_states import EB, W
sys.stdout.reconfigure(encoding='utf-8')
base_p, rec_p, dist_p, ne_p, plates, ohm_p = sys.argv[1:7]
load = lambda p: json.load(open(p, encoding='utf-8'))
EA = Transformer.from_crs(4326, 6933, always_xy=True).transform
U = lambda *g: unary_union([x for x in g if x is not None])

# ---- Shapes to build from ----
def polys(g, least=0.0004):
    p = [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > least]
    return unary_union(p) if p else Polygon()
DIST = {}
for r, rings in zip(shp.dbf(dist_p + '.dbf'), shp.shp(dist_p + '.shp')):
    g = Polygon()
    for ring in rings: g = g.symmetric_difference(make_valid(Polygon(ring).simplify(0.002)))
    DIST.setdefault((r['ST_NM'].replace('Arunanchal', 'Arunachal'), r['DISTRICT']), []).append(g)
DIST = {k: unary_union(v) for k, v in DIST.items()}
def D(state, names=None):
    want = [k for k in DIST if k[0] == state] if names is None else [(state, n) for n in names.split(',')]
    return unary_union([DIST[k] for k in want]).buffer(0.004)
PROV = defaultdict(list)
for f in load(ne_p)['features']:
    p = f['properties']
    if p['admin'] in ('Afghanistan', 'Sri Lanka', 'Nepal', 'Pakistan'): PROV[p['admin'], p['name']].append(make_valid(shape(f['geometry'])))
def N(country, names): return unary_union([g for n in names.split(',') for g in PROV[country, n]]).buffer(0.004) if all(PROV[country, n] for n in names.split(',')) else sys.exit(f'no province: {names}')
def plate(year, name):
    p = next(p for p in load(os.path.join(plates, f'{year}.json'))['polities'] if p['name'] == name)
    return unary_union([make_valid(Polygon(r)) for r in p.get('rings') or [p['ring']]])
OHM = {e['id']: e for e in load(ohm_p)['elements']}
def O(i):
    way = lambda inner: [LineString([(p['lon'], p['lat']) for p in m['geometry'] if p]) for m in OHM[i]['members']
                         if m['type'] == 'way' and len(m.get('geometry', [])) > 1 and (m.get('role') == 'inner') == inner]
    area = lambda ls: unary_union(list(polygonize(unary_union(ls)))) if ls else Polygon()
    return area(way(False)).difference(area(way(True)))
_curated = load(rec_p)['features']
CUR = {f['properties']['id']: make_valid(shape(f['geometry'])) for f in _curated if f['geometry']}
SRC = dict(dist='Outline: 2011 districts, DataMeet (CC BY)', ne='Outline: modern provinces, Natural Earth', j1398='Outline: Joppen, Historical Atlas of India, 1914, plate 13',
           j1525='Outline: Joppen, Historical Atlas of India, 1914, plate 14', ohm='Outline: OpenHistoricalMap (CC0)', base='Outline: Cliopatria (CC BY 4.0), adjusted', zone='Outline: a circle around the capital, cut halfway to its neighbours')

# ---- A working copy of the base, split and altered as needed ----
SEG = defaultdict(list)     # polity -> [from, to, shape, properties, touched]
for f in load(base_p)['features']:
    p = f['properties']
    if p['type'] == 'POLITY' and not p['aggregate']: SEG[p['polity']].append([p['from'], p['to'], None, p, False, f['geometry']])
geom = lambda s: s[2] if s[2] is not None else make_valid(shape(s[5]))
def split(k, y0, y1):
    """Segments of a state inside y0..y1, cut so that none crosses either end."""
    out = []
    for s in SEG[k]:
        a, b = s[0], s[1]
        if b < y0 or a > y1: out.append(s); continue
        if a < y0: out.append([a, y0 - 1, *s[2:]])
        out.append([max(a, y0), min(b, y1), *s[2:]])
        if b > y1: out.append([y1 + 1, b, *s[2:]])
    SEG[k] = out; return [s for s in out if s[0] >= y0 and s[1] <= y1]
def alter(k, y0, y1, fn=None, pages=(), outline=(), **props):
    hit = split(k, y0, y1); assert hit, (k, y0, y1)
    for s in hit:
        if fn: s[2] = polys(fn(geom(s)))
        q = {**s[3], **props}
        if pages: q['sources'] = list(dict.fromkeys([*q.get('sources', []), *[x if x.startswith('http') else W + x for x in pages], *[SRC[o] for o in (outline or ['base'])]]))
        s[3], s[4] = q, True
def cut(k, y0, y1, g, **kw): alter(k, y0, y1, lambda s: s.difference(g), **kw)
def drop(k, y0, y1):
    gone = split(k, y0, y1); assert gone, (k, y0, y1); GONE[k].append((y0, y1)); SEG[k] = [s for s in SEG[k] if s not in gone]
GONE = defaultdict(list)
def at(k, y): return geom(next(s for s in SEG[k] if s[0] <= y <= s[1]))
def add(k, name, y0, y1, g, pages, summary, outline=('dist',), control='direct', conf='reconstructed', **props):
    p = dict(polity=k, name=name, control=control, confidence=conf, summary=summary, sources=[x if x.startswith('http') else W + x for x in pages] + [SRC[o] for o in outline], **props)
    if any(s[0] <= y1 and s[1] >= y0 for s in SEG[k]): drop(k, y0, y1)
    SEG[k].append([y0, y1, polys(g), p, True, None])
under = lambda lord: dict(control='subordinate', overlord=lord)
R, G, AS, AP, KA, OD, TN, KL, MP, MH = 'Rajasthan', 'Gujarat', 'Assam', 'Andhra Pradesh', 'Karnataka', 'Odisha', 'Tamil Nadu', 'Kerala', 'Madhya Pradesh', 'Maharashtra'
AFG = lambda n: N('Afghanistan', n)
AF_ALL = unary_union([g for (c, _), v in PROV.items() if c == 'Afghanistan' for g in v])

# ==== Known errors ====
# Mahajanapadas: the data draws sixteen near-identical boxes. A circle around each capital, shared halfway with neighbours, says no more than is known.
CAPITAL = {'anga': (87.0, 25.24, 105), 'magadha': (85.42, 25.03, 100), 'kasi': (83.0, 25.32, 95), 'kosala': (82.05, 27.52, 130), 'vajji': (85.13, 25.99, 95), 'malla': (83.89, 26.74, 85), 'cedi': (80.4, 25.2, 110),
           'vatsa': (81.39, 25.34, 85), 'kuru': (77.24, 28.61, 120), 'pancala': (79.13, 28.37, 115), 'matsya': (76.18, 27.45, 100), 'surasena': (77.67, 27.5, 80), 'asmaka': (77.9, 18.66, 130), 'avanti': (75.77, 23.18, 170),
           'gandhara': (72.82, 33.75, 115), 'kamboja': (74.0, 34.6, 95)}
import unicodedata
def plain(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalpha() and ord(c) < 128)
JAN = {k: plain(SEG[k][0][3]['name'].replace('Janapada of ', '')) for k in SEG if SEG[k][0][3].get('memberOf') == '(Mahajanapadas)' and SEG[k][0][3]['name'].startswith('Janapada of')}
JAN = {k: v for k, v in JAN.items()}; assert set(JAN.values()) == set(CAPITAL), set(JAN.values()) ^ set(CAPITAL)
def zone(n):
    x, y, r = CAPITAL[n]; c = Point(FWD(x, y)); z = c.buffer(r)
    for m, (a, b, _) in CAPITAL.items():
        if m == n: continue
        q = Point(FWD(a, b)); dx, dy = q.x - c.x, q.y - c.y; L = (dx * dx + dy * dy) ** .5
        if L > 2 * r + 5: continue
        mx, my, ux, uy = (c.x + q.x) / 2, (c.y + q.y) / 2, dx / L, dy / L; w = 1e3
        z = z.intersection(Polygon([(mx - uy * w, my + ux * w), (mx + uy * w, my - ux * w), (mx + uy * w - ux * w, my - ux * w - uy * w), (mx - uy * w - ux * w, my + ux * w - uy * w)]))
    return transform(INV, z)
magadha = [(s[0], s[1], geom(s)) for k in SEG if k.startswith('magadha-') for s in SEG[k]]
for k, n in JAN.items():
    first, last = min(s[0] for s in SEG[k]), max(s[1] for s in SEG[k])
    note = 'The Kamboja heartland is uncertain. Some place it further west, in Afghanistan.' if n == 'kamboja' else 'The circle marks the area around the capital. No borders are known.'
    for a, b, m in [(first, min(last, -501), None)] + [(max(first, a), min(last, b), m) for a, b, m in magadha]:
        if a > b: continue
        alter(k, a, b, lambda _: zone(n) if m is None else zone(n).difference(m), pages=['Mahajanapadas'], outline=['zone'], confidence='reconstructed', dateNote=note, summary='One of the sixteen "great realms" named in early Buddhist and Jain texts.')
drop('mahajanapadas', -480, -451)       # a second placeholder on the Vajji capital, after Magadha had taken it

# Alexander
alex = at('ptolemaic-kingdom', -325); drop('ptolemaic-kingdom', -326, -324)
add('macedonian-empire', 'Macedonian Empire', -326, -324, alex, ['Macedonia_(ancient_kingdom)'], "Alexander the Great's empire, which reached the Punjab in 326 BCE.", outline=['base'])

# Maurya: Ashoka's edicts at Kandahar show the empire reached Arachosia. How fast it shrank after him is not known.
arachosia = AFG('Kandahar,Zabul')
alter('maurya-empire', -291, -226, lambda g: U(g, arachosia), pages=['Kandahar_Greek_Edicts_of_Ashoka'], outline=['base', 'ne'], dateNote="Edicts of Ashoka found at Kandahar show that the empire reached southern Afghanistan.")
cut('seleucid-empire', -291, -226, arachosia)
alter('maurya-empire', -225, -171, pages=['Maurya_Empire'], confidence='debated', dateNote='The empire broke up after Ashoka, but when each region was lost is not known. The data shrinks it all at once in 225 BCE.')

# Satavahanas: the later start (Michael's choice), with the other dates on tap.
drop('satavahana-dynasty', -225, -71)
alter('satavahana-dynasty', -70, 223, pages=['Satavahana_dynasty'], confidence='debated',
      dateNote='When the dynasty began is disputed. This map uses the 1st century BCE. Many scholars say the late 2nd century BCE, and the Puranic king lists imply the 3rd.')

# Early Tamil kingdoms: one fixed shape for centuries
for k in ('early-cholas', 'early-cheras', 'early-pandyas'):
    alter(k, min(s[0] for s in SEG[k]), max(s[1] for s in SEG[k]), confidence='reconstructed', dateNote='The outline is schematic: the data keeps one shape for centuries.')

# Delhi around 1320, and the end of the Yadavas and Kakatiyas
khalji, yadava, kakatiya = at('khalji-dynasty', 1320), at('yadava-dynasty', 1320), at('kakatiya-dynasty', 1320)
drop('khalji-dynasty', 1321, 1325); drop('yadava-dynasty', 1318, 1325); drop('kakatiya-dynasty', 1324, 1325)
alter('khalji-dynasty', 1318, 1320, lambda g: U(g, yadava), pages=['Khalji_dynasty', 'Seuna_dynasty'])
T = 'Third dynasty of the Delhi Sultanate, founded when Ghazi Malik took the throne in 1320.'
add('tughlaq-dynasty', 'Tughlaq Dynasty', 1321, 1323, U(khalji, yadava).difference(kakatiya), ['Tughlaq_dynasty'], T, outline=['base'])
add('tughlaq-dynasty', 'Tughlaq Dynasty', 1324, 1325, U(khalji, yadava, kakatiya), ['Tughlaq_dynasty', 'Kakatiya_dynasty'], T, outline=['base'])

# Sindh: Habbaris to Mahmud's raid, then the Soomras
sindh = at('sind-habbari-dynasty', 1100); samma = at('sind-samma-dynasty', 1360)
drop('sind-habbari-dynasty', 1026, 1201); drop('sind-samma-dynasty', 1344, 1351)
S = 'Local dynasty that held Sindh after the Habbaris, at times paying tribute to stronger neighbours.'
add('soomra-dynasty', 'Soomra Dynasty', 1026, 1201, sindh, ['Soomra_dynasty', 'Habbari_Emirate'], S, outline=['base'], dateNote='Sources for this dynasty are scarce, and its dates are approximate.')
add('soomra-dynasty', 'Soomra Dynasty', 1202, 1351, samma, ['Soomra_dynasty'], S, outline=['base'], dateNote='Sources for this dynasty are scarce, and its dates are approximate.')

# Vijayanagara after Talikota
AR = 'After the defeat at Talikota in 1565 the Aravidu kings ruled a shrinking realm from the south-east.'
east = U(D(AP, 'Chittoor,Y.s.r.,Sri Potti Sriramulu Nellore'), D(TN, 'Vellore,Thiruvallur,Kancheepuram,Chennai,Tiruvannamalai'))
wide = U(east, D(AP, 'Anantapur,Kurnool,Prakasam'), D(KA, 'Kolar,Chikkaballapura,Bangalore,Bangalore Rural,Ramanagara,Tumkur,Mysore,Mandya,Chamrajnagar'), D(TN))
for a, b, g, n in ((1572, 1614, wide, 'The governors (nayakas) of the south owed the king allegiance but were largely independent.'), (1615, 1642, U(east, D(AP, 'Anantapur')), 'Civil war after 1614 left the nayakas of the south effectively independent.'), (1643, 1652, east, 'Golconda and Bijapur overran most of what was left in these years.')):
    add('vijayanagara-empire', 'Vijayanagara Empire', a, b, g, ['Aravidu_dynasty', 'Sriranga_III'], AR, dateNote=n)

southern = U(*(at(k, 1600) for k in ('bijapur-sultanate', 'nayaks-of-madurai', 'kingdom-of-mysore')))   # already separate in the data
cut('vijayanagara-empire', 1572, 1652, southern)

# Nepal before unification
nepal = at('gorkha-kingdom', 1700); hills = nepal.intersection(U(N('Nepal', 'Karnali,Mahakali,Seti,Dhawalagiri,Gandaki,Bheri,Rapti'), N('Nepal', 'Lumbini').intersection(box(82, 27.75, 85, 29)))).intersection(box(80, 27.75, 85, 31))
baise = hills.intersection(U(N('Nepal', 'Karnali,Mahakali,Seti,Bheri'), N('Nepal', 'Rapti').intersection(box(82, 28.05, 82.75, 30)))); valley = Point(85.35, 27.7).buffer(0.3)
gorkha = Point(84.63, 28.1).buffer(0.27); chaubisi = hills.difference(baise)
drop('gorkha-kingdom', 1588, 1787)
GP = ['Gorkha_kingdom']; GS = 'Small hill kingdom that began the unification of Nepal under Prithvi Narayan Shah after 1743.'
add('gorkha-kingdom', 'Gorkha Kingdom', 1559, 1743, gorkha, GP, GS, outline=['ne'], dateNote='Before 1743 this was one of the Chaubisi, the "twenty-four" hill states.')
add('gorkha-kingdom', 'Gorkha Kingdom', 1744, 1768, U(gorkha, box(84.5, 27.75, 85.3, 28.4)).difference(valley), GP, GS, outline=['ne'], dateNote='The outline is a rough guide to a kingdom that was growing year by year.')
add('gorkha-kingdom', 'Gorkha Kingdom', 1769, 1774, U(gorkha, N('Nepal', 'Bagmati,Janakpur,Narayani')), GP, GS, outline=['ne'], dateNote='Gorkha took the Kathmandu Valley in 1768 and 1769 and became the Kingdom of Nepal.')
add('chaubisi-rajya', 'Chaubisi states', 1450, 1785, chaubisi, ['Chaubisi_Rajya'], 'Two dozen small hill kingdoms of the Gandaki basin, among them Kaski, Lamjung and Palpa.', outline=['ne'], dateNote='The start is approximate. Gorkha and Nepal absorbed these states one by one from 1744.')
add('baise-rajya', 'Baisi states', 1450, 1788, baise, ['Baise_Rajya'], 'Twenty-two small kingdoms of the Karnali and Bheri basins, among them Jumla and Doti.', outline=['ne'], dateNote='The start is approximate: they formed after the Khasa kingdom broke up. Nepal absorbed them by about 1790.')
drop('kathmandu', 1202, 1761)
add('kathmandu', 'Malla kingdoms', 1201, 1768, valley, ['Malla_dynasty_(Nepal)'], 'Newar kings of the Kathmandu Valley, divided among several cities in the later centuries.', outline=['ne'])

# The Marathas before 1718
swarajya = U(D(MH, 'Raigarh,Ratnagiri,Satara,Pune,Sindhudurg,Kolhapur'), D(MH, 'Thane').intersection(box(72.8, 18.8, 73.6, 19.4)))
gingee = D(TN, 'Viluppuram,Vellore'); MA = ['Shivaji', 'Maratha_Empire']; MS = "Shivaji's kingdom in the western Deccan, founded with his coronation at Raigad in 1674."
add('maratha-empire', 'Maratha Kingdom', 1674, 1676, swarajya, MA, MS)
add('maratha-empire', 'Maratha Kingdom', 1677, 1689, U(swarajya, gingee), MA + ['Deccan_wars'], MS, dateNote='The southern block is around Gingee, held as a second base. Its outline is approximate.')
add('maratha-empire', 'Maratha lands', 1690, 1717, U(swarajya, D(TN, 'Viluppuram')), MA + ['Deccan_wars'], "The Mughals took Raigad and executed Shivaji's son in 1689, but Maratha armies fought on across the Deccan.", control='contested', claimants=['maratha-empire', 'mughal-empire'],
    dateNote='Shahu was released in 1707 and the emperor recognised Maratha claims by 1719.')
add('maratha-empire', 'Maratha Kingdom', 1718, 1720, swarajya, MA, MS)

# Sindh and Baluchistan
talpur = at('talpur-dynasty', 1820)
alter('talpur-dynasty', 1822, 1842, lambda _: talpur, pages=['Talpur_dynasty'], dateNote='Cut back to Sindh. The data also gave the Talpurs Baluchistan.')
drop('talpur-dynasty', 1843, 1894)      # Britain conquered Sindh in 1843; Khairpur, the part left to them, is a princely state
alter('british-east-india-company', 1843, 1858, lambda g: U(g, talpur), pages=['Talpur_dynasty'])
kalat = O(2922445).difference(U(talpur, CUR['ps-khairpur_1843']))
add('kalat', 'Khanate of Kalat', 1666, 1875, kalat, ['Khanate_of_Kalat'], 'Brahui khanate of Baluchistan. It won sovereign status from the Afghan empire in 1758.', outline=['ohm'], dateNote='The outline is of its widest extent in the mid-18th century. Its grip on the fringes varied.')
bhutan = at('kingdom-of-bhutan', 1920); alter('kingdom-of-bhutan', 1939, 1946, lambda _: bhutan, dateNote='The data makes Bhutan jump in size in 1939. The earlier outline is used here.')

# Ceylon and Burma were not part of the Raj
ceylon, burma = O(2848313), O(2848255)
add('british-ceylon', 'British Ceylon', 1815, 1946, ceylon, ['British_Ceylon'], 'A Crown colony run separately from India. It took in the whole island after Kandy fell in 1815.', outline=['ohm'], conf='well-documented')
add('british-ceylon', 'British Ceylon', 1802, 1814, ceylon, ['British_Ceylon'], 'The former Dutch coast, taken by the Company in 1796 and made a Crown colony in 1802.', outline=['ohm'], conf='well-documented')
cut('british-east-india-company', 1802, 1814, ceylon.buffer(0.1))
add('british-burma', 'British Burma', 1937, 1946, burma, ['British_rule_in_Burma'], 'Separated from British India in 1937 as a colony of its own.', outline=['ohm'], conf='well-documented', dateNote='Japan occupied much of the country during the Second World War.')
cut('british-east-india-company', 1815, 1858, ceylon.buffer(0.1)); cut('british-raj', 1859, 1946, ceylon.buffer(0.1)); cut('british-raj', 1937, 1946, burma.buffer(0.03))

# Afghanistan
south = AFG('Kandahar,Hilmand,Zabul,Uruzgan,Ghazni,Paktika,Paktya,Khost,Logar,Wardak,Kabul,Kapisa,Parwan,Laghman,Nangarhar,Kunar'); west = AFG('Hirat,Farah,Badghis,Ghor,Nimroz')
DP = ['Durrani_Empire', 'Ahmad_Shah_Durrani']; DS = 'Afghan empire founded at Kandahar by Ahmad Shah Durrani in 1747.'
early = at('durrani-empire', 1750)
add('durrani-empire', 'Durrani Empire', 1747, 1750, U(early, south), DP, DS, outline=['base', 'ne'], dateNote='Ahmad Shah took Kandahar, Ghazni and Kabul first. Herat fell to him in late 1750.')
add('durrani-empire', 'Durrani Empire', 1751, 1751, U(early, south, west), DP, DS, outline=['base', 'ne'])
cut('afsharid-iran', 1747, 1750, U(south, AFG('Badakhshan'))); cut('afsharid-iran', 1751, 1751, U(south, west, AFG('Badakhshan')))
karkota = at('karkota-dynasty', 650); balkh = at('karkota-dynasty', 610); drop('karkota-dynasty', 592, 643)
add('karkota-dynasty', 'Karkota Dynasty', 625, 643, karkota, ['Karkota_dynasty'], 'Kings of Kashmir, whose best known ruler was Lalitaditya.', outline=['base'], dateNote="The chronicler Kalhana's stories of conquests in Afghanistan are not accepted by most historians.")
add('tokhara-yabghus', 'Yabghus of Tokharistan', 625, 643, balkh, ['Tokhara_Yabghus'], 'Western Turk rulers of the lands on both sides of the Oxus.', outline=['base'])
cut('lohara-dynasty', 1056, 1259, AF_ALL.buffer(0.15), dateNote='Trimmed to Kashmir. The data also gave the dynasty north-east Afghanistan.')
herat, kandahar = AFG('Hirat,Badghis,Farah'), AFG('Kandahar,Hilmand,Uruzgan,Zabul')
apart = U(herat, kandahar, AFG('Nimroz'))     # Nimroz (Sistan) was cut off from Kabul too; who held it is left open
HS = 'One of three states left in Afghanistan by the break-up of the Durrani empire. Kabul took it in 1863.'
for a, b in ((1818, 1855), (1857, 1862)): add('herat-state', 'Herat', a, b, herat, ['Herat_State'], HS, outline=['ne'], dateNote='Herat had already been under separate Durrani princes for much of the time since 1793.')
for a, b in ((1818, 1839), (1843, 1855)): add('principality-of-kandahar', 'Kandahar', a, b, kandahar, ['Principality_of_Kandahar'], 'Ruled by the Dil brothers of the Barakzai family until Kabul conquered it in 1856.', outline=['ne'])
KP = ['Emirate_of_Afghanistan']; kabul = at('durrani-empire', 1825)
cut('durrani-empire', 1818, 1823, apart, pages=['Durrani_Empire']); drop('durrani-empire', 1824, 1827)
add('emirate-of-afghanistan', 'Kabul', 1824, 1827, kabul.difference(apart), KP, 'The Barakzai state at Kabul that grew into the Emirate of Afghanistan.', outline=['base'], dateNote='The north was in practice held by local rulers for much of this time.')
cut('emirate-of-afghanistan', 1828, 1839, apart, pages=KP); cut('durrani-dynasty', 1840, 1845, herat); cut('durrani-dynasty', 1843, 1845, kandahar)
cut('emirate-of-afghanistan', 1846, 1855, apart, pages=KP); cut('emirate-of-afghanistan', 1857, 1862, herat, pages=KP)
sakastan = at('indo-scythians', 200); drop('indo-scythians', 91, 282)
add('indo-parthians', 'Indo-Parthians', 91, 224, sakastan, ['Indo-Parthian_kingdom'], 'After losing the Indus lands to the Kushans they kept Sakastan until the Sasanians took it about 224.', outline=['base'])
alter('sasanian-empire', 225, 282, lambda g: U(g, sakastan), pages=['Indo-Parthian_kingdom'])

# Bharatpur, and Company land in 1825
add('bharatpur', 'Bharatpur', 1722, 1825, D(R, 'Bharatpur'), ['Bharatpur_State'], 'Jat kingdom west of Agra, founded by Badan Singh in 1722.', dateNote='The outline is that of the later princely state. The kingdom was larger in the 1760s.')

add('mandi', 'Mandi', 1820, 1845, CUR['ps-mandi_1846'], ['Mandi_State'], 'Hill state on the Beas. It allied itself to the British by a grant of October 1846.', dateNote='The data coloured this as Company land. Its standing towards the Sikhs of Lahore before 1846 has not been checked.')

# Arunachal: who governed (Michael's choice). No state before 1914, then British; Tawang stays Tibetan.
tawang = D('Arunachal Pradesh', 'Tawang'); arunachal = D('Arunachal Pradesh').difference(tawang); AN = 'Arunachal Pradesh is left plain before 1914 because no state governed it.'
for k, a, b in (('qing-dynasty', 1700, 1911), ('tibet', 1700, 1913), ('british-east-india-company', 1820, 1858), ('british-raj', 1859, 1913)):
    for s in list(SEG[k]):
        y0, y1 = max(a, s[0]), min(b, s[1])
        if y0 <= y1 and geom(s).intersection(arunachal).area > 0.02: cut(k, y0, y1, arunachal)
alter('british-raj', 1914, 1946, lambda g: U(g, arunachal).difference(tawang), pages=['McMahon_Line'], outline=['base', 'dist'])
cut('tibet', 1914, 1946, U(arunachal, tawang)); cut('kingdom-of-bhutan', 1914, 1946, arunachal)
add('tawang', 'Tawang (Tibet)', 1914, 1946, tawang, ['Tawang', 'McMahon_Line'], 'Run by Tibet until 1951.', conf='debated', colour='tibet',
    dateNote='A line agreed by Britain and Tibet in 1914 put Tawang in India. Britain did not enforce it for two decades, then administered the part south of the Se La from 1944.')

# Kashmir (Michael's choice): Aksai Chin striped, Gilgit British from 1935
aksai = D('Jammu & Kashmir', 'Leh (ladakh)').difference(CUR['ps-kashmir-and-jammu_1859'].buffer(0.02)).intersection(box(77.8, 33.5, 81, 36.5)).buffer(-0.03).buffer(0.03)
AK = 'High desert where no border was ever agreed. British maps drew the line in different places.'
for a, b, other in ((1846, 1911, 'qing-dynasty'), (1912, 1946, 'republic-of-china')):
    add('aksai-chin', 'Aksai Chin', a, b, aksai, ['Aksai_Chin'], AK, conf='debated', control='contested', claimants=['kashmir-and-jammu', other], dateNote='The Johnson line of 1865 put it in Kashmir. Britain proposed a different line to China in 1899, and nothing was settled.')
add('gilgit-lease', 'Gilgit (leased to Britain)', 1935, 1946, CUR['ps-kashmir-and-jammu_1859'].difference(CUR['ps-kashmir-and-jammu_1935']), ['Gilgit_Agency'], 'Leased from the ruler of Jammu and Kashmir in 1935 and run by a British political agent.', outline=['ohm'], conf='well-documented', colour='british-raj')

# ==== The 13 missing states ====
# 1 Ahom
upper = D(AS, 'Sivasagar,Dibrugarh'); mid = U(upper, D(AS, 'Jorhat,Golaghat,Tinsukia,Lakhimpur,Dhemaji')); large = U(mid, D(AS, 'Nagaon,Marigaon,Sonitpur')); full = U(large, D(AS, 'Darrang,Udalguri,Kamrup,Kamrup Metropolitan,Nalbari,Baksa,Barpeta'))
for a, b, g, n in ((1228, 1522, upper, 'For its first three centuries the kingdom stayed small.'), (1523, 1535, mid, 'It annexed the Chutiya kingdom in 1523.'), (1536, 1681, large, 'By 1536 it reached the Kolong river. Wars with the Mughals moved the western border back and forth from 1616.'), (1682, 1821, full, 'After 1682 the western border was fixed at the Manas river.')):
    add('ahom-kingdom', 'Ahom Kingdom', a, b, g, ['Ahom_kingdom'], 'Kingdom of the Brahmaputra valley founded by the Tai prince Sukapha. It held off repeated Mughal invasions.', dateNote=n + (' Burma overran it from 1817 to the 1820s, and the British took it by treaty in 1826.' if b == 1821 else ''))
# 2 Gujarat, 3 Malwa
guj, mal = plate(1525, 'Gujarat'), plate(1525, 'Malwa'); GU = ['Gujarat_Sultanate']; GT = 'Sultanate that broke from Delhi in 1394, with its capital at Ahmedabad from 1411. Akbar annexed it in 1573.'
add('gujarat-sultanate', 'Gujarat Sultanate', 1394, 1471, plate(1398, 'Gujarat'), GU, GT, outline=['j1398'])
add('gujarat-sultanate', 'Gujarat Sultanate', 1472, 1530, guj, GU, GT, outline=['j1525'])
add('gujarat-sultanate', 'Gujarat Sultanate', 1531, 1536, U(guj, mal), GU + ['Malwa_Sultanate'], GT, outline=['j1525'], dateNote='It held Malwa from 1531 to 1537. The Mughal emperor Humayun briefly occupied both in 1535.')
add('gujarat-sultanate', 'Gujarat Sultanate', 1537, 1573, guj, GU, GT, outline=['j1525'])
MW = ['Malwa_Sultanate']; MT = 'Sultanate founded by a Delhi governor, Dilawar Khan, and ruled from Mandu.'
add('malwa-sultanate', 'Malwa Sultanate', 1401, 1475, plate(1398, 'Malwa'), MW, MT, outline=['j1398'])
add('malwa-sultanate', 'Malwa Sultanate', 1476, 1530, mal, MW, MT, outline=['j1525'], dateNote='Mewar held much of it for a short time after 1519. Gujarat annexed it in 1531.')
add('malwa-sultanate', 'Malwa Sultanate', 1537, 1562, mal, MW, MT, outline=['j1525'], dateNote='Restored in part from 1537. It was under the Sur rulers of Delhi for some of these years, before the Mughals took it in 1562.')
# 4 Gajapati
ganga = at('eastern-ganga-kingdom', 1400); drop('eastern-ganga-kingdom', 1434, 1439)
delta = D(AP, 'East Godavari,West Godavari,Krishna'); coast = U(delta, D(AP, 'Guntur,Prakasam,Sri Potti Sriramulu Nellore')); GJ = ['Gajapati_Empire']; GG = 'Kings of Odisha who followed the Eastern Gangas, with their capital at Cuttack.'
north = U(ganga, D('West Bengal', 'Purba Medinipur') if ('West Bengal', 'Purba Medinipur') in DIST else None)
for a, b, g, n in ((1434, 1453, north, 'The outline for the early years is that of the Eastern Ganga kingdom.'), (1454, 1467, U(north, coast, D(TN, 'Thiruvallur,Chennai,Kancheepuram,Viluppuram,Cuddalore')), 'At its peak around 1464 it ran down the coast towards Tiruchirappalli.'),
                   (1468, 1512, U(north, coast), 'The far south was lost after about 1467. These dates are approximate.'), (1513, 1541, U(north, D(AP, 'East Godavari')), 'Vijayanagara took the lands south of the Godavari in the 1510s. The year used is approximate.')):
    add('gajapati-empire', 'Gajapati Kingdom', a, b, g, GJ, GG, outline=['base', 'dist'], dateNote=n)
# 5 Mewar, 6 Marwar, 7 Amber
core = D(R, 'Udaipur,Rajsamand,Chittaurgarh,Bhilwara'); peak = U(core, D(R, 'Ajmer,Bundi,Tonk,Pratapgarh,Dungarpur,Banswara,Sirohi,Sawai Madhopur,Karauli'), D(MP, 'Mandsaur,Neemuch')); MM = ['Kingdom_of_Mewar']; ME = 'Kingdom of the Sisodia Rajputs, ruled from Chittor and later Udaipur.'
add('mewar', 'Mewar', 1326, 1432, core, MM, ME, dateNote='The Sisodias retook Mewar in 1326, after Delhi had captured Chittor in 1303.')
add('mewar', 'Mewar', 1433, 1527, peak, MM, ME, dateNote='At its widest under Rana Kumbha and Rana Sanga, from near Mandu to Bayana. The outline is approximate.')
add('mewar', 'Mewar', 1528, 1567, core, MM, ME)
add('mewar', 'Mewar', 1568, 1614, D(R, 'Udaipur,Rajsamand'), MM, ME, dateNote='Akbar took Chittor in 1568. Rana Pratap and his son fought on from the hills.')
add('mewar', 'Mewar', 1615, 1707, core, MM, ME, dateNote='Mewar came to terms with the Mughals in 1615 and rebelled again from 1679.', **under('mughal-empire'))
add('mewar', 'Mewar', 1708, 1817, core, MM, ME, dateNote='Independent in practice as Mughal power declined.')
marwar = D(R, 'Jodhpur,Barmer,Jalor,Pali,Nagaur'); MK = ['Kingdom_of_Marwar']; MR = 'Kingdom of the Rathore Rajputs, ruled from Jodhpur since the city was founded in 1459.'
add('jodhpur', 'Marwar', 1459, 1580, marwar, MK, MR, dateNote='The Rathores had held Pali since 1243 and Mandore since 1395. The Mughals took much of the kingdom in the 1560s.')
add('jodhpur', 'Marwar', 1583, 1678, marwar, MK, MR, dateNote='Annexed by Akbar in 1581, then restored under a Mughal vassal in 1583.', **under('mughal-empire'))
add('jodhpur', 'Marwar', 1679, 1707, marwar, MK, MR, control='contested', claimants=['jodhpur', 'mughal-empire'], dateNote='Aurangzeb took Marwar under direct rule in 1679. The Rathores fought until his death in 1707.')
add('jodhpur', 'Marwar', 1708, 1817, marwar, MK, MR)
amber = D(R, 'Jaipur,Dausa'); JP = ['Kingdom_of_Amber']; JS = 'Kingdom of the Kachhwaha Rajputs, ruled from Amber and, from 1727, Jaipur.'
add('jaipur', 'Amber', 1500, 1561, amber, JP, JS, dateNote='The kingdom goes back to the 11th century, but little is recorded of its extent before 1500.')
add('jaipur', 'Amber', 1562, 1707, amber, JP, JS, dateNote='A Mughal vassal from 1562, when Raja Bharmal came to terms with Akbar.', **under('mughal-empire'))
add('jaipur', 'Jaipur', 1708, 1817, CUR['ps-jaipur_1818'], JP, JS, dateNote='Sawai Jai Singh II won the kingdom back from the Mughals in 1708.')
for k in ('gujarat-sultanate', 'malwa-sultanate'): cut(k, 1433, 1527, peak)     # Mewar at its widest took land from both
# 8 Eastern Chalukyas
vengi = D(AP, 'Srikakulam,Vizianagaram,Visakhapatnam,East Godavari,West Godavari,Krishna,Guntur'); VP = ['Eastern_Chalukyas']; VS = 'Kings of Vengi in the Godavari and Krishna deltas, descended from a brother of the Chalukya king Pulakeshin II.'
add('eastern-chalukyas', 'Eastern Chalukyas', 624, 642, vengi, VP, VS, dateNote='Governors for the Chalukyas of Badami at first, and probably independent once Pulakeshin II died.', **under('chalukya-dynasty'))
add('eastern-chalukyas', 'Eastern Chalukyas', 643, 1000, vengi, VP, VS, dateNote='At times forced to accept the Rashtrakutas as overlords.')
add('eastern-chalukyas', 'Eastern Chalukyas', 1001, 1070, vengi, VP, VS, dateNote='Under Chola influence from about 1001. The end date is approximate.', **under('chola-empire'))
# 9 Western Gangas
gangavadi = D(KA, 'Mysore,Hassan,Mandya,Ramanagara,Chamrajnagar,Tumkur,Kolar,Chikkaballapura,Bangalore,Bangalore Rural'); WP = ['Western_Ganga_dynasty']; WS = 'Rulers of Gangavadi in southern Karnataka, with their capital at Talakad on the Kaveri.'
add('western-gangas', 'Western Gangas', 350, 549, gangavadi, WP, WS)
add('western-gangas', 'Western Gangas', 550, 753, gangavadi, WP, WS, dateNote='Allies and vassals of the Chalukyas of Badami.', **under('chalukya-dynasty'))
add('western-gangas', 'Western Gangas', 754, 859, gangavadi, WP, WS, dateNote='A century of struggle against the Rashtrakutas, who held much of Gangavadi at times.')
add('western-gangas', 'Western Gangas', 860, 973, gangavadi, WP, WS, dateNote='Allies and vassals of the Rashtrakutas. The start of this period is approximate.', **under('rashtrakuta-dynasty'))
add('western-gangas', 'Western Gangas', 974, 1004, gangavadi, WP, WS, dateNote='The Cholas conquered the kingdom around 1000.')
# 10 Hindu Shahis, with the Zunbils to the south
kabulistan = AFG('Kabul,Kapisa,Parwan,Logar,Wardak'); passes = AFG('Laghman,Nangarhar,Kunar'); PK = unary_union([g for (c, _), v in PROV.items() if c == 'Pakistan' for g in v])
gandhara = PK.intersection(Polygon([(70.6, 34.6), (71.2, 33.2), (71.2, 32.2), (73.4, 32.2), (73.9, 33.6), (73.4, 34.8), (72.2, 35.3), (71.2, 35.1)]))
punjab = U(PK, D('Punjab')).intersection(Polygon([(71.2, 32.4), (72.0, 31.3), (74.2, 30.6), (76.4, 30.6), (76.4, 32.2), (74.6, 32.9), (73.9, 33.6), (71.2, 33.2)]))
drop('turk-shahis', 822, 874); HP = ['Hindu_Shahis']; HH = 'Dynasty of Kabul, Gandhara and the Punjab that followed the Turk Shahis.'
for a, b, g, n in ((822, 869, U(kabulistan, passes, gandhara), 'The founding date comes from an era used in their inscriptions.'), (870, 963, U(passes, gandhara), 'The Saffarids took Kabul about 870. The Shahis won it back for a time.'),
                   (964, 1000, U(passes, gandhara, punjab), 'The reign of Jayapala. How far they held the Punjab is uncertain.'), (1001, 1026, U(gandhara, punjab).intersection(box(71.9, 30, 77, 34.2)), 'They lost the lands west of the Indus to Mahmud of Ghazni in 1001.')):
    add('hindu-shahis', 'Hindu Shahis', a, b, g, HP, HH, outline=['ne'], dateNote=n)
zabul = AFG('Zabul,Ghazni,Kandahar,Uruzgan'); cut('turk-shahis', 680, 821, zabul)
add('zunbils', 'Zunbils', 680, 870, zabul, ['Zunbil_dynasty'], 'Rulers of Zabulistan who held off Arab armies for almost two centuries.', outline=['ne'])
# 11 Travancore
venad = D(KL, 'Thiruvananthapuram,Kollam').union(D(TN, 'Kanniyakumari')); TV = ['Travancore']
add('travancore', 'Travancore', 1729, 1745, venad, TV, 'Kingdom built up by Marthanda Varma of Venad from 1729.', dateNote='He annexed the states to the north from the 1740s. The year of growth used here is approximate.')
add('travancore', 'Travancore', 1746, 1794, CUR['ps-travancore_1795'], TV, 'Kingdom built up by Marthanda Varma, who beat the Dutch at Colachel in 1741.', outline=['ohm'], dateNote='A treaty of 1788 already accepted British dominance.')
# 12 Kandy
hill = N('Sri Lanka', 'Mahanuvara,Mātale,Nuvara Ĕliya,Badulla'); inland = U(hill, N('Sri Lanka', 'Mŏṇarāgala,Pŏḷŏnnaruva,Anurādhapura,Kuruṇægala,Kægalla,Ratnapura,Vavuniyāva')); allk = U(hill, N('Sri Lanka', 'Mŏṇarāgala,Pŏḷŏnnaruva,Anurādhapura,Ampāra,Maḍakalapuva,Trikuṇāmalaya'))
KK = ['Kingdom_of_Kandy']; KS = 'Last independent Sinhalese kingdom, in the hills of the island. The British took it by treaty in 1815.'
for a, b, g, n in ((1521, 1581, hill, 'Kandy had its own rulers from the late 15th century and broke free of Kotte after 1521.'), (1592, 1637, allk, 'Restored in 1592 after ten years under the kingdom of Sitawaka.'), (1638, 1765, allk, 'It joined the Dutch against the Portuguese from 1638.'), (1766, 1814, inland, 'It gave up its last stretches of coast to the Dutch. The year used, 1766, is approximate.')):
    add('kingdom-of-kandy', 'Kingdom of Kandy', a, b, g, KK, KS, outline=['ne'], dateNote=n)
    for k in ('portuguese-ceylon', 'dutch-ceylon', 'dutch-east-india-company', 'british-ceylon', 'spanish-empire', 'portuguese-colonies'):
        for s in list(SEG[k]):
            y0, y1 = max(a, s[0]), min(b, s[1])
            if y0 <= y1 and geom(s).intersection(g).area > 0.01: cut(k, y0, y1, g)
add('kingdom-of-sitawaka', 'Kingdom of Sitawaka', 1582, 1591, hill, KK, 'Sinhalese kingdom that broke from Kotte in 1521 and took Kandy in 1582.', outline=['ne'], dateNote='Only the Kandyan hills it held for these ten years are drawn, not its own land in the south-west.')
# 13 Sikkim
sikkim = O(2922714); darjeeling = D('West Bengal', 'Darjiling'); SP = ['Kingdom_of_Sikkim', EB + 'Sikkim']; SS = 'Himalayan kingdom founded in 1642, when Phuntsog Namgyal was made the first Chogyal.'
add('sikkim', 'Sikkim', 1642, 1775, U(sikkim, darjeeling), SP, SS, outline=['ohm', 'dist'], dateNote='It was larger in the late 17th century, but its early borders are not well recorded.')
add('sikkim', 'Sikkim', 1776, 1815, U(sikkim, darjeeling), SP, SS, outline=['ohm', 'dist'], control='contested', claimants=['sikkim', 'kingdom-of-nepal'], dateNote='At war with the Gurkhas of Nepal, who overran most of the country, until the British restored it in 1816.')
add('sikkim', 'Sikkim', 1816, 1838, U(sikkim, darjeeling), SP, SS, outline=['ohm', 'dist'])
add('sikkim', 'Sikkim', 1839, 1860, sikkim, SP, SS, outline=['ohm'], dateNote='Darjeeling was ceded to the British in the 1830s, and they took the plains in 1849.')

# ==== Write ====
F = []
for k, segs in SEG.items():
    done = sorted((s for s in segs if s[4]), key=lambda s: s[0]); merged = []
    for s in done:
        g = polys(make_valid(set_precision(polys(make_valid(geom(s))).simplify(0.01), 0.001))); assert not g.is_empty, (k, s[0])
        p = {a: b for a, b in s[3].items() if a not in ('id', 'from', 'to', 'type', 'aggregate', 'memberOf', 'wikidata', 'spanFrom', 'spanTo', 'km2', 'label')}
        if merged and merged[-1][1] + 1 == s[0] and merged[-1][3] == p and merged[-1][2].equals(g): merged[-1][1] = s[1]
        else: merged.append([s[0], s[1], g, p])
    for a, b, g, p in merged:
        if b == 1946: b = 1947      # the last frame reads 1946 but is labelled 1947
        big = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); c = maximum_inscribed_circle(big, tolerance=0.02); x, y = c.coords[0]
        F.append(dict(type='Feature', properties=dict(id=f'fx-{k}_{a}', **{'polity': k, 'from': a, 'to': b, 'control': 'direct', 'sources': ([W + p['wikipedia'].replace(' ', '_')] if p.get('wikipedia') else []) + [SRC['base']], 'region': True, 'status': 'draft', **p},
            km2=round(transform(EA, g).area / 1e6), label=[round(x, 2), round(y, 2), round(c.length, 2)]), geometry=mapping(g)))
    for y0, y1 in GONE.get(k, []):
        left = [(y0, y1)]
        for a, b, *_ in merged: left = [q for u, v in left for q in ([(u, v)] if b < u or a > v else [(u, a - 1), (b + 1, v)]) if q[0] <= q[1]]
        for u, v in left: F.append(dict(type='Feature', properties=dict(id=f'fx-{k}_{u}_removed', polity=k, name=k, **{'from': u, 'to': v}, removed=True, status='draft', sources=['See data/qa/known_issues.csv and scripts/build_history.py']), geometry=None))
ids = [f['properties']['id'] for f in F]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
keep = [f for f in _curated if not f['properties']['id'].startswith('fx-')]
json.dump(dict(type='FeatureCollection', features=keep + F), open(rec_p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, separators=(',', ':'))
bad = [(f['properties']['id'], len(f['properties'].get('summary', ''))) for f in F if len(f['properties'].get('summary', '')) > 240]
print(len(F), 'records,', sum(f['geometry'] is None for f in F), 'removals,', len({f['properties']['polity'] for f in F}), 'states;', os.path.getsize(rec_p) // 1024, 'KB; long summaries:', bad)
