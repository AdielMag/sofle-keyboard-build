"""Lowest solid surface above the PCB top (z 20.82) over a KiCad-coordinate rectangle, V13 assembly."""
import numpy as np, trimesh
from meshlib import load
from pcbgeo import T
PCB_TOP=20.82
_S={}
def parts(side):
    """V13 printed parts in assembly pose (keyplate +19.22, trackpad cover flipped skin-up, OLED hood)."""
    if side not in _S:
        from clearance import solids
        _S[side]=[(n,m,(0,0,0)) for n,m in solids(side).items()]
    return _S[side]
def ceiling(side,x,y):
    best=(99,None)
    for nm,m,(dx,dy,dz) in parts(side):
        o=np.array([[x-dx,y-dy,PCB_TOP-dz+0.01]]); loc,_,_=m.ray.intersects_location(o,np.array([[0,0,1.]]))
        if len(loc):
            z=loc[:,2].min()+dz
            if z<best[0]: best=(round(float(z),2),nm)
    return best
def scan(side,x0,y0,x1,y1,step=1.0):
    rows=[]
    for ky in np.arange(y0,y1+1e-6,step):
        for kx in np.arange(x0,x1+1e-6,step):
            cx,cy=T(side,kx,ky); rows.append((kx,ky,cx,cy)+ceiling(side,cx,cy))
    return rows
if __name__=='__main__':
    # nice!nano 18 x 33.3, USB end at KiCad y 38.6 (silk -18.58 from U1 y 56); board kicad x 92..110, y 38.6..71.9
    for side in ('right','left'):
        r=scan(side,92,38.6,110,71.9,1.5)
        zs=np.array([q[4] for q in r])
        print(side,'MCU footprint ceiling: min',zs.min(),'max',zs.max())
        for band in [(38.6,45),(45,55),(55,65),(65,72)]:
            sel=[q for q in r if band[0]<=q[1]<band[1]]
            print('  kicad y %4.1f-%4.1f (case y %.1f-%.1f): min ceiling %s by %s'%(band+(151.745-band[1],151.745-band[0])+min((q[4],q[5]) for q in sel)))
    # OLED region (left) 12 x 38 module: pins row at kicad y 74.6, x 96.7..104.32 -> module x 94.5..106.5, y 38.6..76.6
    r=scan('left',94.5,38.6,106.5,76.6,1.5); print('left OLED area ceiling min',min((q[4],q[5]) for q in r))
