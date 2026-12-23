"""Lay several parts out on one 270 x 270 mm plate, as 3MF files with separate objects.
The Q2 keeps an 11 x 16 mm corner at the front left clear, so pieces 262 mm wide can't share a plate.
Run build_parts.py and door-frames/build_frames.py first. Needs numpy, manifold3d, trimesh, networkx, lxml."""
import os, itertools, numpy as np, trimesh
from manifold3d import Manifold, Mesh
H=os.path.dirname(os.path.abspath(__file__)); GAP=2.0
PLATES={
 'plate_small-parts_print-1':[('feeder-pad/pad_frame_with_holes_print-1',3,19),('rfid/A_coil_case_print-1',30,65),
   ('servo/servo_holder_print-1',130,65),('feeder-pad/pad_spacer_PRINT-2',168,65),('feeder-pad/pad_spacer_PRINT-2',193,65),
   ('feeder-pad/pad_outside_plate_PRINT-2',168,125),('feeder-pad/pad_outside_plate_PRINT-2',193,125)]}
os.makedirs(H+'/plates',exist_ok=True)
for name,items in PLATES.items():
    sc=trimesh.Scene(); solids=[]
    for i,(p,x,y) in enumerate(items):
        k=trimesh.load(f'{H}/{p}.stl'); k.apply_translation([x,y,0]-k.bounds[0]); n=f'{os.path.basename(p)}_{i+1}'
        assert k.bounds[0][0]>=11 or k.bounds[0][1]>=16,(n,'in the Q2 keep-out corner')
        assert k.bounds[0].min()>=0 and k.bounds[1][:2].max()<=268,(n,k.bounds)
        sc.add_geometry(k,node_name=n,geom_name=n); solids.append((n,Manifold(Mesh(k.vertices.astype(np.float32),k.faces.astype(np.uint32)))))
    for (a,m),(b,q) in itertools.combinations(solids,2): assert m.min_gap(q,GAP+1)>=GAP,(a,b)
    f=f'{H}/plates/{name}.3mf'; sc.export(f); r=trimesh.load(f)
    print(name,'objects',len(r.geometry),'size',r.extents.round(1),'cm3',round(sum(g.volume for g in r.geometry.values())/1000,1))
