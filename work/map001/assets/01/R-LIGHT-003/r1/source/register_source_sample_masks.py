"""Pre-register coarse actual native camera ray masks by original mesh/material role, before reviewing lighting photos."""
from pathlib import Path
import sys,json,numpy as np,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];geo=Path(sys.argv[sys.argv.index('--')+1]);D=json.loads((geo/'native-geometry-manifest.json').read_text());receipt=json.loads((r/'tests/native-primary.json').read_text());cameras=receipt['variants']['baseline']['actual_camera']
verts=[];faces=[];roles=[];registry={}
def classify(path,mat):
 if 'InnerRear' in path or 'InnerSide' in path:
  if 'Plaster' in mat:return 'interior_plaster'
  return 'interior_other'
 if 'Rowan' in path:return 'interior_parquet'
 if 'Elsen' in path or 'Idra' in path:return 'original_furniture'
 if 'MerrinCeiling' in path:return 'interior_ceiling'
 if 'ActualPavement' in path or 'NeighbourPavement' in path:return 'exterior_pavement'
 if 'PrimaryEntrance' in path or 'StreetNeighbour' in path or 'WindowToSideStreet' in path:
  if 'Stone' in mat:return 'original_opening_stone'
  if 'Plaster' in mat:return 'original_outer_plaster'
  return 'original_opening_other'
 return 'other_original_geometry'
for obj in D['objects']:
 T=np.asarray(obj['world']);m=T[:3].T;t=T[3]
 for key,mt in obj['parts']:
  material=D['materials'][mt]
  if material.get('transparent',0)>0:continue
  v=np.fromfile(geo/(key+'.xyz'),dtype='<f4').reshape(-1,3)@m.T+t;f=np.fromfile(geo/(key+'.idx'),dtype='<i4').reshape(-1,3)
  label=classify(obj['path'],material.get('resource',''));idx=registry.setdefault(label,len(registry));offset=len(verts);verts.extend(v.tolist());faces.extend((f+offset).tolist());roles.extend([idx]*len(f))
B=BVHTree.FromPolygons(verts,faces,all_triangles=True);roles=np.array(roles);labels=[None]*len(registry)
for k,i in registry.items():labels[i]=k
W,H=640,384;points=[];data={}
for name,c in cameras.items():
 T=np.array(c['transform']);eye=T[3];right,up,back=T[:3];tan=math.tan(math.radians(c['fov_vertical'])/2.)
 hits={}
 for y in range(2,H,4):
  for x in range(2,W,4):
   vec=-back+right*((2*(x+.5)/W-1)*tan*(W/H))+up*((1-2*(y+.5)/H)*tan);vec/=np.linalg.norm(vec)
   p,n,face,dist=B.ray_cast(Vector(eye),Vector(vec),min(float(c['far']),80.))
   key=labels[int(roles[face])] if face is not None else 'unoccluded_open_or_sky'
   hits.setdefault(key,[]).append([x,y])
 data[name]=hits
o=r/'evidence/native-source-camera-ray-sample-mask.json';o.write_text(json.dumps({'scope':'Coarse fixed 4-pixel original native camera sampling, all original source opaque triangles, transparent glass omitted in source ray classification. Non-photometric, not live GPU. Object/material groups determined before visual review, no image-dependent favorable-area selection.','actual_original_source_manifest_sha256':hashlib.sha256((geo/'native-geometry-manifest.json').read_bytes()).hexdigest(),'actual_source_opaque_triangles':len(roles),'width':W,'height':H,'pixel_sample_mask_xy':data},separators=(',',':'))+'\n')
print({k:{g:len(v)for g,v in x.items()}for k,x in data.items()})
