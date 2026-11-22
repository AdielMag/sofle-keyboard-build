"""Mesh loading / section helpers for the V12/V13 fit checks (trimesh + shapely)."""
import os, warnings; warnings.filterwarnings('ignore')
import trimesh, numpy as np
from shapely.geometry import Polygon
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def path(ver,part):
    d=os.path.join(ROOT,ver,'one-piece')
    if part=='cover': return os.path.join(d,'sofle_v9_right_trackpad_cover_1p0.stl')
    side,kind=part.split('_'); kind={'case':'case','key':'keyplate'}[kind]
    return os.path.join(d,f'sofle_{ver}_onepiece_{side}_{kind}.stl')
_c={}
def load(part,ver='v12'):
    k=(ver,part)
    if k not in _c: _c[k]=trimesh.load(path(ver,part))
    return _c[k]
def section(m,z):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    g=Polygon()
    if s is None: return g
    for loop in s.discrete:
        if len(loop)<4: continue
        g=g.symmetric_difference(Polygon(loop[:,:2]).buffer(0))
    return g
def polys(g):
    if g.is_empty: return []
    return list(g.geoms) if hasattr(g,'geoms') else [g]
def column(m,x,y,dz=0.0):
    loc,_,_=m.ray.intersects_location(np.array([[x,y,200.]]),np.array([[0,0,-1.]]),multiple_hits=True)
    return sorted(set(round(float(l[2])+dz,2) for l in loc),reverse=True)
