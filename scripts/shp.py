"""Minimal reader for polygon shapefiles, so pyshp is not needed."""
import struct
def dbf(p):
    b=open(p,'rb').read(); n,h,r=struct.unpack('<IHH',b[4:12]); F=[];o=32
    while b[o]!=13: F.append((b[o:o+11].split(b'\0')[0].decode(),b[o+16])); o+=32
    out=[]
    for i in range(n):
        q=h+i*r+1; d={}
        for k,l in F: d[k]=b[q:q+l].decode('latin1').strip(); q+=l
        out.append(d)
    return out
def shp(p):
    b=open(p,'rb').read(); o=100; out=[]
    while o<len(b):
        ln=struct.unpack('>I',b[o+4:o+8])[0]*2; s=b[o+8:o+8+ln]; o+=8+ln
        if struct.unpack('<I',s[:4])[0]==0: out.append([]); continue
        np_,npt=struct.unpack('<II',s[36:44]); parts=list(struct.unpack(f'<{np_}I',s[44:44+4*np_]))+[npt]
        xy=struct.unpack(f'<{2*npt}d',s[44+4*np_:44+4*np_+16*npt]); pts=list(zip(xy[::2],xy[1::2]))
        out.append([pts[a:c] for a,c in zip(parts,parts[1:])])
    return out
