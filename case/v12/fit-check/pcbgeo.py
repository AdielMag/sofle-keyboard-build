import kicad, numpy as np, math
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity
root,mods=kicad.load(); M={m['ref']:m for m in mods}
def arcpts(c,s,ang,n=24):
    cx,cy=c; sx,sy=s; r=math.hypot(sx-cx,sy-cy); a0=math.atan2(sy-cy,sx-cx)
    return [(cx+r*math.cos(a0+math.radians(ang)*t/n), cy+r*math.sin(a0+math.radians(ang)*t/n)) for t in range(n+1)]
segs=[]
for e in kicad.edge(root):
    if e[0]=='line': segs.append(LineString([e[1],e[2]]))
    elif e[0]=='arc': segs.append(LineString(arcpts(e[1],e[2],e[3])))
_pl=list(polygonize(unary_union(segs)))
outline=max(_pl,key=lambda p:p.area)
def T(side,x,y): return (x-48.011,151.745-y) if side=='right' else (230.427-x,151.745-y)
def Tgeom(side,g):
    if side=='right': return affinity.affine_transform(g,[1,0,0,-1,-48.011,151.745])
    return affinity.affine_transform(g,[-1,0,0,-1,230.427,151.745])
def fp_box(ref,w,h,dx=0,dy=0):
    """rectangle w x h centred at module origin+offset (module-local, before rot) in KiCad coords"""
    m=M[ref]; b=box(-w/2+dx,-h/2+dy,w/2+dx,h/2+dy)
    b=affinity.rotate(b,-m['rot'],origin=(0,0))  # KiCad rot CCW on screen, y-down
    return affinity.translate(b,m['x'],m['y'])
if __name__=='__main__':
    print('outline area',outline.area,'bounds',outline.bounds,'n polys',len(_pl))
    for side in ['left','right']: print(side,Tgeom(side,outline).bounds)
    # ProMicro pads bounding box
    for ref in ['U1','J3','SW25','RSW1','J2']:
        m=M[ref]; pts=[kicad.to_abs(m,p['local']) for p in m['pads']]
        a=np.array(pts); print(ref,'pads',len(pts),'bbox kicad',a.min(0).round(2),a.max(0).round(2))
