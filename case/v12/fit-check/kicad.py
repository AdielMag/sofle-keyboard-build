import re, math, numpy as np
import os
PCB=os.path.join(os.path.dirname(os.path.abspath(__file__)),"ref","sofle_rgb_v2.1.kicad_pcb")
def tok(s):
    return re.findall(r'\(|\)|"[^"]*"|[^\s()]+',s)
def parse(s):
    t=tok(s); i=0; stack=[[]]
    for x in t:
        if x=='(': stack.append([])
        elif x==')':
            l=stack.pop(); stack[-1].append(l)
        else: stack[-1].append(x.strip('"') if x.startswith('"') else x)
    return stack[0][0]
def find(n,name): return [c for c in n if isinstance(c,list) and c and c[0]==name]
def load():
    root=parse(open(PCB,encoding='utf8').read())
    mods=[]
    for m in find(root,'module'):
        at=find(m,'at')[0]; x,y=float(at[1]),float(at[2]); rot=float(at[3]) if len(at)>3 else 0.0
        ref=[c for c in find(m,'fp_text') if c[1]=='reference'][0][2]
        layer=find(m,'layer')[0][1]
        pads=[]
        for p in find(m,'pad'):
            pat=find(p,'at')[0]; px,py=float(pat[1]),float(pat[2]); prot=float(pat[3]) if len(pat)>3 else 0.0
            size=find(p,'size')[0]; drill=find(p,'drill')
            d=None
            if drill:
                dd=[v for v in drill[0][1:] if not isinstance(v,list)]
                d=[v for v in dd if v not in('oval',)]
                d=[float(v) for v in d]
            pads.append(dict(name=p[1],type=p[2],shape=p[3],local=(px,py),size=(float(size[1]),float(size[2])),drill=d,layers=[l for l in find(p,'layers')[0][1:]]))
        mods.append(dict(ref=ref,name=m[1],layer=layer,x=x,y=y,rot=rot,pads=pads,node=m))
    return root,mods
def to_abs(mod,pt):
    # KiCad: board y down; module rotation angle is CCW as seen on screen (y-down), rotation matrix in KiCad coords:
    a=math.radians(mod['rot']); c,s=math.cos(a),math.sin(a)
    px,py=pt
    # KiCad: x' = x*cos + y*sin ; y' = -x*sin + y*cos (pcbnew with y down)
    return (mod['x']+px*c+py*s, mod['y']-px*s+py*c)
def edge(root):
    out=[]
    for g in find(root,'gr_line'):
        if find(g,'layer')[0][1]=='Edge.Cuts':
            a=find(g,'start')[0];b=find(g,'end')[0]; out.append(('line',(float(a[1]),float(a[2])),(float(b[1]),float(b[2]))))
    for g in find(root,'gr_arc'):
        if find(g,'layer')[0][1]=='Edge.Cuts':
            a=find(g,'start')[0];b=find(g,'end')[0];an=find(g,'angle')[0]
            out.append(('arc',(float(a[1]),float(a[2])),(float(b[1]),float(b[2])),float(an[1])))
    for g in find(root,'gr_circle'):
        if find(g,'layer')[0][1]=='Edge.Cuts':
            a=find(g,'center')[0];b=find(g,'end')[0]; out.append(('circle',(float(a[1]),float(a[2])),(float(b[1]),float(b[2]))))
    return out
if __name__=='__main__':
    root,mods=load()
    print(len(mods))
    for m in mods:
        if not m['ref'].startswith(('D','L')):
            print(m['ref'],m['name'],m['layer'],m['x'],m['y'],m['rot'],len(m['pads']))
    e=edge(root); print(len(e)); 
    import collections; print(collections.Counter(x[0] for x in e))
