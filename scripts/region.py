"""The seven countries the map is about, as one equal-area shape (EPSG:6933)."""
import json
from pyproj import Transformer
from shapely import make_valid
from shapely.geometry import shape
from shapely.ops import transform, unary_union

COUNTRIES = ['Afghanistan', 'India', 'Pakistan', 'Bangladesh', 'Nepal', 'Bhutan', 'Sri Lanka']
# Natural Earth lists the Siachen area separately; it is left out here, as in the first audit.

def region_shape(ne_countries, names=COUNTRIES):
    ea = Transformer.from_crs(4326, 6933, always_xy=True).transform
    f = json.load(open(ne_countries, encoding='utf-8'))['features']
    return unary_union([make_valid(transform(ea, shape(x['geometry']))) for x in f if x['properties']['ADMIN'] in names])
