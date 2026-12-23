"""Clamp-on door frames for the 4 mm cardboard v2 mockup. Needs numpy, manifold3d, trimesh.
Coordinates: u across (0 = opening center), v up (0 = sill), t through the wall (0 = lip face)."""
import os, numpy as np, trimesh
from manifold3d import Manifold, CrossSection
CARD=4.0; W,H=210.0,270.0; DEPTH=10.0
SIDE,END=12.0,4.0      # liner thickness at the sides / top and bottom
FL=14.0; FT=3.0        # flange width, flange and ring thickness
FIT=0.3; SPLIT_MAIN,SPLIT_RING=135.0,185.0
HINGE_V=H-6; HINGE_T={'entry':5.1,'exit':3.7}
SCREWS=[(s*124,v) for s in(-1,1) for v in(-11,60,115,155,225,281)]+[(-40,-12),(40,-12),(0,281)]
OUT=os.path.dirname(os.path.abspath(__file__))
def box(u0,u1,v0,v1,t0,t1): return Manifold.cube([u1-u0,v1-v0,t1-t0]).translate([u0,v0,t0])
def holes(d): 
    m=Manifold()
    for u,v in SCREWS: m+=Manifold.cylinder(40,d/2,d/2,32).translate([u,v,-10])
    return m
LU,LV0,LV1=W/2+SIDE,-END,H+END
def main(kind):
    m=box(-LU-FL,LU+FL,LV0-FL,LV1+FL,0,FT)+box(-LU,LU,LV0,LV1,0,DEPTH)
    m-=box(-W/2,W/2,0,H,-1,20)
    m+=box(-W/2-1,-W/2+5,-1,H-26,0,2.2)+box(W/2-5,W/2+1,-1,H-26,0,2.2)+box(-W/2-1,W/2+1,-1,5,0,2.2)
    m-=holes(3.4)
    rod=Manifold.cylinder(11,1.35,1.35,32).rotate([0,90,0])
    t=HINGE_T[kind]
    return m-rod.translate([W/2-.5,HINGE_V,t])-rod.translate([-W/2-10.5,HINGE_V,t])
def ring():
    m=box(-LU-FL,LU+FL,LV0-FL,LV1+FL,0,FT)-box(-LU-FIT,LU+FIT,LV0-FIT,LV1+FIT,-1,9)
    return m-holes(3.4)
def cut(m,at,low): return m^(box(-400,400,-400,at-.1,-50,50) if low else box(-400,400,at+.1,400,-50,50))
def mesh(m):
    q=m.to_mesh(); return trimesh.Trimesh(np.array(q.vert_properties)[:,:3],np.array(q.tri_verts))
if __name__=='__main__':
    P={'frame_lower_PRINT-2':cut(main('entry'),SPLIT_MAIN,True),'frame_upper_ENTRY_print-1':cut(main('entry'),SPLIT_MAIN,False),
       'frame_upper_EXIT_print-1':cut(main('exit'),SPLIT_MAIN,False),'ring_lower_PRINT-2':cut(ring(),SPLIT_RING,True),'ring_upper_PRINT-2':cut(ring(),SPLIT_RING,False)}
    for n,m in P.items():
        k=mesh(m); k.apply_translation(-k.bounds[0]); k.export(os.path.join(OUT,n+'.stl'))
        r=trimesh.load(os.path.join(OUT,n+'.stl')); print(n,'size',r.extents.round(1),'watertight',r.is_watertight,'bodies',r.body_count,'cm3',round(r.volume/1000,1)); assert r.extents[0]<268 and r.extents[1]<268
