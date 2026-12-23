"""Servo holder, grid sections, feeder pad mounts and RFID test parts for the 4 mm cardboard mockup.
Needs numpy, manifold3d, trimesh. Run from anywhere: python3 build_parts.py"""
import os, sys, math, numpy as np, trimesh
from manifold3d import Manifold, Mesh, CrossSection, JoinType, OpType
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'door-frames'))
from build_frames import box, mesh
def cyl(x,y,d,z0=-50,h=100): return Manifold.cylinder(h,d/2,d/2,32).translate([x,y,z0])
def poly(pts): 
    c=CrossSection([pts]); return c if c.area()>0 else CrossSection([pts[::-1]])
def xz(pts,y0,y1):   # polygon in x,z extruded along y
    return poly([(a,b) for a,b in pts]).extrude(y1-y0).rotate([90,0,0]).translate([0,y1,0])
def rrect(w,h,r): return CrossSection.square([w-2*r,h-2*r],True).offset(r,JoinType.Round,2.0,48) if r else CrossSection.square([w,h],True)

# ---- servo holder: same axes as the door frame (u, v, t). Sits on the entry frame's ring, t = 10 ----
SU,SV,TAB=-115.0,13.0,22.3    # servo shaft position, height of the servo's tabs
def servo_holder():
    m=box(-131,-120,-16,66,10,13)
    for a,b in((SV-15,SV-6.2),(SV+16.9,SV+25)):
        m+=box(-121,-109,a,b,10,TAB)
        m+=xz([(-121,10),(-121,TAB-1),(-129,13),(-129,10)],a,b)
    for v in(-11,60): m-=cyl(-124,v,3.4)
    for v in(SV-8.6,SV+19.2): m-=cyl(SU,v,1.7,TAB-9,20)
    return m

# ---- grid sections: 4 x 4 of the v2 large holes, or the same area with the small holes ----
PX,PY=610/12,430/9; BAR,LOW,RIM,FL,FT,DEEP=1.7,0.9,2.5,14.0,3.0,10.0
GW,GH=4*PX+2*RIM-BAR,4*PY+2*RIM-BAR
GSCREWS=[(x*(GW/2+7),y*(GH/2+7)) for x in(-1,1) for y in(-1,0,1)]
def grid(small):
    c=lambda w,h,z:Manifold.cube([w,h,z],True).translate([0,0,z/2])
    m=c(GW+2*FL,GH+2*FL,FT)+c(GW,GH,DEEP)-c(GW-2*RIM,GH-2*RIM,99)
    for i in range(1,4): m+=box(-2*PX+i*PX-BAR/2,-2*PX+i*PX+BAR/2,-GH/2,GH/2,0,DEEP)+box(-GW/2,GW/2,-2*PY+i*PY-BAR/2,-2*PY+i*PY+BAR/2,0,DEEP)
    if small:
        for i in range(4): m+=box(-1.5*PX+i*PX-LOW/2,-1.5*PX+i*PX+LOW/2,-GH/2,GH/2,0,DEEP)+box(-GW/2,GW/2,-1.5*PY+i*PY-LOW/2,-1.5*PY+i*PY+LOW/2,0,DEEP)
    for x,y in GSCREWS: m-=cyl(x,y,3.4)
    return m
def grid_ring():
    c=lambda w,h:Manifold.cube([w,h,FT],True).translate([0,0,FT/2])
    m=c(GW+2*FL,GH+2*FL)-Manifold.cube([GW+.8,GH+.8,99],True)
    for x,y in GSCREWS: m-=cyl(x,y,3.4)
    return m

# ---- feeder pad frame: the v2 part with screw holes in its two ears ----
EAR_U,EAR_Z=108.5,(14,34)
def load(p):
    k=trimesh.load(p); return Manifold(Mesh(k.vertices.astype(np.float32),k.faces.astype(np.uint32)))
def pad_frame():
    p=os.path.join(HERE,'..','stl','pad_frame.stl'); m=load(p)
    for u in(-EAR_U,EAR_U):
        for z in EAR_Z: m-=Manifold.cylinder(300,1.7,1.7,32,True).rotate([0,90,0]).translate([0,u,z])
    return m
def ear_plate(t):
    m=box(-7.5,7.5,0,44,0,t)
    for z in EAR_Z: m-=cyl(0,z,3.4)
    return m

# ---- RFID: the stock coil is about 46 x 33 x 3 mm ----
def coil_case():
    m=(rrect(84,43,4)).extrude(1.2)+rrect(56,43,3).extrude(5.2)
    m-=rrect(50,37,1).extrude(9).translate([0,0,1.2])
    m-=box(20,40,-3,3,2.2,9)               # wire exit
    for x in(-35,35): m-=(rrect(3.4,16,1.69)).extrude(9).translate([x,0,-1])
    return m
def slant_head():                          # fits the v2 riser. +x faces the cat
    w=1.8; k=w*math.sqrt(2)
    o=rrect(56,64,7).extrude(100)^xz([(-40,0),(40,0),(40,12),(-24,76),(-40,76)],-50,50)
    i=rrect(52.4,60.4,5.2).extrude(100)^xz([(-40,-1),(40,-1),(40,12-k),(-24+w-k,76-w),(-40,76-w)],-50,50)
    m=o-i
    rod=Manifold.cylinder(90,1.7,1.7,32,True).rotate([0,90,0]).translate([0,0,3])
    return m-rod
LW,LH=160.0,238.0                          # walk-through gap of the big loop
def loop_frame():
    b=10.0; g=4.0; T=10.0
    def lay(o,z,h): return rrect(LW+2*b-2*o,LH+2*b-2*o,30-o).extrude(h).translate([0,0,z])
    s=[]; n=16                             # V groove around the outside holds the wire
    for a,z in((0,0),(0,8.8)): s.append(lay(a,z,1.2))
    st=(8.8-1.2)/n
    for j in range(n):
        z=1.2+j*st; mid=z+st/2; d=g*(1-abs(mid-5)/3.8); s.append(lay(d,z,st))
    m=Manifold.batch_boolean(s,OpType.Add)-rrect(LW,LH,22).extrude(30).translate([0,0,-5])
    m+=box(-50,50,-LH/2-b,-LH/2+4,0,1.2)
    for x in(-35,35): m-=cyl(x,-LH/2-3,3.4)
    return m
def loop_foot():                           # L bracket, one on each side of the loop at both screw holes
    m=box(0,24,0,60,0,3)+box(0,24,0,3,0,14)
    m-=Manifold.cylinder(30,1.7,1.7,32,True).rotate([90,0,0]).translate([12,0,7])
    for y in(25,50): m-=cyl(12,y,3.4)
    return m
PARTS={'servo':{'servo_holder_print-1':servo_holder},
 'grids':{'grid_large_PRINT-2':lambda:grid(False),'grid_small_PRINT-2':lambda:grid(True),'grid_ring_PRINT-4':grid_ring},
 'feeder-pad':{'pad_frame_with_holes_print-1':pad_frame,'pad_spacer_PRINT-2':lambda:ear_plate(6.1),'pad_outside_plate_PRINT-2':lambda:ear_plate(2)},
 'rfid':{'A_coil_case_print-1':coil_case,'B_slant_head_print-1':slant_head,'C_loop_frame_print-1':loop_frame,'C_loop_foot_PRINT-4':loop_foot}}
if __name__=='__main__':
    for d,ps in PARTS.items():
        os.makedirs(os.path.join(HERE,d),exist_ok=True)
        for n,f in ps.items():
            k=mesh(f()); k.apply_translation(-k.bounds[0]); p=os.path.join(HERE,d,n+'.stl'); k.export(p); r=trimesh.load(p)
            print(f'{d}/{n}',r.extents.round(1),'watertight',r.is_watertight,'bodies',r.body_count,'cm3',round(r.volume/1000,1)); assert r.extents[0]<268 and r.extents[1]<268
