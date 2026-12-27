"""Draws img/style-preview.png: the same data with hard borders and with the proposed soft borders.
Usage: python make_style_preview.py <cliopatria_south_asia.geojson> <natural_earth_dir> <ashokan_edicts.csv> <out.png>
Fade widths (sigma, km) are design choices, not estimates of how wide any frontier was."""
import sys, csv, warnings; warnings.filterwarnings('ignore')
import numpy as np, geopandas as gpd, shapely, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
import cv2
from pyproj import Transformer
src, ne, edicts, out = sys.argv[1:5]
P='+proj=lcc +lat_1=12.5 +lat_2=33 +lat_0=22.5 +lon_0=80 +datum=WGS84 +units=km'
X0,X1,Y0,Y1=-1650,1650,-1900,1650; C=4
xs=np.arange(X0,X1,C); ys=np.arange(Y1,Y0,-C); XX,YY=np.meshgrid(xs,ys)
g=gpd.read_file(src).to_crs(P); g['geometry']=g.geometry.make_valid()
land=gpd.read_file(f'{ne}/ne_50m_land.geojson').cx[50:110,0:50].clip((50,0,110,50)).to_crs(P).union_all()
riv=gpd.read_file(f'{ne}/ne_50m_rivers_lake_centerlines.geojson').cx[55:100,3:42].to_crs(P)
riv=riv[riv.scalerank<=6]
dis=gpd.read_file(f'{ne}/ne_10m_admin_0_disputed_areas.geojson').cx[72:97.5,24:38].to_crs(P)
LAND=shapely.contains_xy(land,XX,YY)
blur=lambda z,km: cv2.GaussianBlur(z,(0,0),km/C,borderType=cv2.BORDER_REPLICATE)
T=Transformer.from_crs(4326,P,always_xy=True)
SEA=np.array([.863,.902,.918]); PAPER=np.array([.957,.953,.937])
COL={'Maurya Empire':'#B4552D','Seleucid Empire':'#5B7F95','Early Cholas':'#7A8B3A','Early Pandyas':'#A08A2E','Early Cheras':'#5E8C6A',
 'Anurādhapura':'#7D6BA0','Greco-Bactrian Kingdom':'#8AA0AE','Mughal Empire':'#3F7D5C','Safavid Dynasty':'#8C6D46','Bijapur Sultanate':'#B4783A','Golconda Sultanate':'#9A4F5C',
 'Ahmadnagar Sultanate':'#6E7FA8','Republic of India':'#D08A3C','Islamic Republic of Pakistan':'#4F8A6B','Kingdom of Nepal':'#9A5560','Kingdom of Bhutan':'#B59A3D','Sri Lanka':'#7D6BA0','Burma':'#8C8576','Tibet':'#8FA3A8','Kingdom of Afghanistan':'#8D86A6',"People's Republic of China":'#A9A08C'}
rgb=lambda h:np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
def draw(ax,year,fade,hard=False,dots=False,dispute=False,labels=()):
    s=g[(g['from']<=year)&(g['to']>=year)&(g['type']=='POLITY')&~g['name'].str.startswith('(')]
    # source polygons miss the true coast by up to tens of km: ignore unclaimed land within 40 km of the sea when blurring
    anyp=np.zeros(XX.shape,bool)
    for ge in s.geometry: anyp|=shapely.contains_xy(ge,XX,YY)
    near=cv2.dilate((~LAND).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))).astype(bool)
    KNOWN=LAND&(anyp|~near)
    num=np.zeros(XX.shape+(3,)); den=np.zeros(XX.shape)
    for n,ge in zip(s['name'],s.geometry):
        if ge.area<2500: continue
        m=shapely.contains_xy(ge,XX,YY)
        if hard or fade==0: a=(m&LAND).astype(float)
        else:
            # Gaussian blur of the polity, divided by the same blur of the land, so frontiers fade but coasts stay crisp
            a=blur((m&KNOWN).astype(np.float32),fade)/np.maximum(blur(KNOWN.astype(np.float32),fade),1e-4)*LAND
        c=rgb(COL.get(n,'#A7A296')); num+=a[...,None]*c; den+=a
    al=np.clip(den,0,1)*.78; col=num/np.maximum(den,1e-6)[...,None]
    img=np.where(LAND[...,None],PAPER*(1-al[...,None])+col*al[...,None],SEA)
    ax.imshow(img,extent=(X0,X1,Y0,Y1),interpolation='bilinear',zorder=1)
    riv.plot(ax=ax,color='#7FA3B5',lw=.6,alpha=.8,zorder=2)
    gpd.GeoSeries([land]).boundary.plot(ax=ax,color='#8FA0A6',lw=.5,zorder=3)
    if hard or fade==0:
        gpd.GeoSeries([x.intersection(land) for x in s.geometry]).boundary.plot(ax=ax,color='#3B3B3B',lw=1.1,zorder=4)
    if dispute:
        dis.plot(ax=ax,facecolor='none',edgecolor='#2F2F2F',hatch='////',lw=.7,ls='--',alpha=.8,zorder=5)
    if dots:
        for r in csv.DictReader(open(edicts)):
            x,y=T.transform(float(r['lon']),float(r['lat'])); ax.plot(x,y,'o',ms=5,mfc='#2B2B2B',mec='white',mew=.9,zorder=6)
    for t,lo,la,sz in labels:
        x,y=T.transform(lo,la); ax.text(x,y,t,ha='center',va='center',fontsize=sz,color='#242424',zorder=7,path_effects=[pe.withStroke(linewidth=3,foreground=(1,1,1,.75))])
    ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_xlabel(''); ax.set_ylabel(''); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color('#C9C9C4')
plt.rcParams['font.family']='Inter'
f,ax=plt.subplots(2,2,figsize=(12,14.3)); f.patch.set_facecolor('white')
L1=[('Maurya',79.5,23.2,15),('Tamil polities',76.2,8.6,10),('Anuradhapura',83.3,7.6,10)]
draw(ax[0,0],-250,0,hard=True,labels=L1)
draw(ax[0,1],-250,95,dots=True,labels=[('Maurya',81.3,21.7,15),('Tamil polities',75.0,8.8,10),('Anuradhapura',83.6,7.6,10)])
draw(ax[1,0],1600,38,labels=[('Mughal',78,25.6,15),('Safavid',64.6,30.2,10),('Tibet',88,31.5,10),('Bijapur',74.6,17.1,9),('Golconda',80.4,16.9,9)])
draw(ax[1,1],1950,0,dispute=True,labels=[('India',78.5,22.2,15),('Pakistan',68,29,10),('East Pakistan',90.3,22.4,8.5),('Nepal',84,28.4,9),('Ceylon',82.9,7.6,9)])
for a,t,d in zip(ax.flat,['Usual atlas style, c. 250 BCE','Proposed, c. 250 BCE','Proposed, c. 1600','Proposed, 1950'],
  ['One flat colour, one firm line','Wide fade. Dots: Ashokan edict sites (approx.)','Narrower fade: denser records','Surveyed lines. Hatching: disputed today']):
    a.set_title(t,loc='left',fontsize=16,fontweight='bold',pad=26,color='#1E1E1E'); a.text(0,1.018,d,transform=a.transAxes,fontsize=12,color='#555')
plt.subplots_adjust(left=.015,right=.985,top=.945,bottom=.045,wspace=.04,hspace=.14)
f.text(.015,.014,'Boundaries: Cliopatria (CC BY 4.0), clipped. Coast, rivers and disputed areas: Natural Earth. Blank land means no polity is recorded in the dataset.',fontsize=10.5,color='#666')
f.savefig(out,dpi=110); print('ok')
