"""Actual source depth witness through the original opaque sidewalk for the same visual geometry.
Unlike mixed wall/doorway sightlines, this intentionally looks from under the original opaque pavement.
Not a game mechanism, collision simulation, or real-world physical process.
"""
from pathlib import Path
import json,sys,numpy as np,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];p=Path(sys.argv[sys.argv.index('--')+1])/'actual-opaque-ray-mesh.npz';d=np.load(p);B=BVHTree.FromPolygons(d['verts'].tolist(),d['faces'].tolist(),all_triangles=True)
src=json.loads((r/'tests/native-motion-primary.json').read_text());F=[np.asarray(k).reshape(-1,3,3)for k in src['actual_native_closed_face_vertices_by_role']];cases=[]
for i,fr in enumerate(src['actual_native_motion_frames']):
 for k,a in enumerate(fr['native_mesh_instances']):
  if a['opacity']<.2:continue
  T=np.array(a['world']);A=T[:3].T;P=T[3];tr=F[a['shape_role']]@A.T+P
  points=tr.mean(1);eye=np.array([P[0],-.42,P[2]]);rays=points-eye
  length=np.linalg.norm(rays,axis=-1);V=rays/length[:,None];dist=[]
  for u in V:
   hit=B.ray_cast(Vector(eye),Vector(u),3.)[3];dist.append(float(hit)if hit is not None else np.inf)
  dist=np.array(dist);count=int((dist+1e-5<length).sum());cases.append({'native_frame':i,'source_piece':k,'targeted_native_actual_face_centres':len(points),'nearer_original_opaque_surface_hits':count,'open_or_other':len(points)-count})
(R:=r/'evidence/actual-opaque-pavement-negative.json').write_text(json.dumps({'scope':'Original exact opaque source triangle mesh, actual captured native film face target centres from directly beneath actual sidewalk; original opaque hit before each target. Unlike mixed wall/door aperture, no requirement that a view from behind the open doorway be occluded. Initial mixed wall outcome preserved separately.','opaque_source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'cases':cases,'total_targeted_actual_native_faces':sum(x['targeted_native_actual_face_centres']for x in cases),'total_nearer_opaque_source_hits':sum(x['nearer_original_opaque_surface_hits']for x in cases)},indent=2)+'\n')
print('Actual opaque pavement targeted rays',sum(x['targeted_native_actual_face_centres']for x in cases),'blocked',sum(x['nearer_original_opaque_surface_hits']for x in cases))
