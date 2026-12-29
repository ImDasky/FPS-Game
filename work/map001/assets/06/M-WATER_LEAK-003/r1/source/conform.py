"""Create a detached decorative damp-trail skin from exact original wall and sidewalk triangles.
Source meshes are read only; each generated face lies 0.35mm toward eye/up from the real support."""
import numpy as np,struct,json,hashlib,sys
from pathlib import Path
r=Path(__file__).resolve().parents[1];a=Path(sys.argv[1]);stock=Path(sys.argv[2]);P=np.array([5.75,.1,-6.7])
wall=a/'wall/SM_URB_ThroughRibbonWall_006.obj';road=stock/'D-SIDEWALK-001/production/D-SIDEWALK-001-Near.glb'
pins=json.loads((a/'raw/court.json').read_text())['original_geometry_fingerprints']
def check(f):
 b=f.read_bytes();d=pins[f.name];assert (len(b),hashlib.sha256(b).hexdigest())==(d['bytes'],d['sha256']);return b
def obj(f):
 vs=[];fs=[]
 for l in check(f).decode().splitlines():
  w=l.split()
  if w[:1]==['v']:vs.append(list(map(float,w[1:4])))
  elif w[:1]==['f']:
   v=[int(x.split('/')[0])-1 for x in w[1:]]
   fs.extend([[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)])
 return np.array(vs),np.array(fs)
def glb(f):
 b=check(f);n=struct.unpack_from('<I',b,12)[0];k=json.loads(b[20:20+n]);start=n+28
 def arr(i):
  x=k['accessors'][i];v=k['bufferViews'][x['bufferView']]
  return np.frombuffer(b,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[x['componentType']],offset=start+v.get('byteOffset',0)+x.get('byteOffset',0),count=x['count']*{'VEC3':3,'SCALAR':1}[x['type']]).reshape(x['count'],-1)
 return [(arr(x['attributes']['POSITION']),arr(x['indices']).reshape(-1,3)) for x in k['meshes'][0]['primitives']]
def clip(poly,axis,limit,sign):
 if not len(poly):return []
 out=[]
 prev=poly[-1];d=(prev[axis]-limit)*sign
 for q in poly:
  e=(q[axis]-limit)*sign
  if (e>=0)!=(d>=0):out.append(prev+(q-prev)*d/(d-e))
  if e>=0:out.append(q.copy())
  prev=q;d=e
 return out
vertices,faces=obj(wall);mat=np.array([[0,0,-1],[0,1,0],[1,0,0]])
wallparts=[(vertices@mat.T+np.array([6.,.1,-8.]),faces)]
pavement=[(v+np.array([4.,0.,-4.]),ix) for v,ix in glb(road)]
# Wall wraps sidewalk known x=5.75; front shell .25m thick. Clip just below the authentic sill lip and override no original texels.
finds={}
for tag,parts,normal,planes in [
 ('wall',wallparts,np.array([-1,0,0]),[(2,-6.99,1),(2,-6.41,-1),(1,.1001,1),(1,1.38,-1)]),
 ('paving',pavement,np.array([0,1,0]),[(2,-7.12,1),(2,-6.28,-1),(0,5.00,1),(0,5.74965,-1)])]:
 vs=[];fs=[];receipts=[]
 for j,(v,ix) in enumerate(parts):
  for i,f in enumerate(ix):
   tri=v[f]; n=np.cross(tri[1]-tri[0],tri[2]-tri[0]);size=np.linalg.norm(n)
   if size<1e-10:continue
   n=n/size
   if abs(n@normal)<.65:continue
   if tag=='wall' and max(abs(tri[:,0]-5.75))>.00025:continue
   if tag=='paving' and tri[:,1].min()<.084:continue
   poly=tri.tolist();poly=[np.array(x,float) for x in poly]
   for axis,limit,sign in planes:poly=clip(poly,axis,limit,sign)
   if len(poly)<3:continue
   for k in range(1,len(poly)-1):
    pts=np.array([poly[0],poly[k],poly[k+1]])
    if np.linalg.norm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))<1e-9:continue
    if np.cross(pts[1]-pts[0],pts[2]-pts[0])@normal<0:pts=pts[[0,2,1]]
    loc=pts+normal*.00035-P
    z=len(vs);vs.extend(loc.tolist());fs.append((z,z+1,z+2))
    D=np.abs((pts-tri[0])@n);assert max(D)<1e-7
    receipts.append({'source_primitive':j,'source_triangle':i,'max_original_plane_difference_m':float(max(D))})
 assert len(fs)>1,tag
 dst=r/'production'/('Calder-'+tag+'.obj')
 with dst.open('w') as f:
  f.write('# Actual donor triangle-conforming detached damp-trail skin\n')
  for v in vs:f.write('v %.9f %.9f %.9f\n'%tuple(v))
  for p in fs:f.write('f %d %d %d\n'%tuple(x+1 for x in p))
 finds[tag]={'triangles':len(fs),'vertices':len(vs),'source_roles':len(parts),'max_donor_plane_error_m':max(t['max_original_plane_difference_m'] for t in receipts),'exact_triangles':receipts,'local_bounds_m':[np.min(vs,axis=0).tolist(),np.max(vs,axis=0).tolist()],'source_file':wall.name if tag=='wall' else road.name,'source_sha256':pins[wall.name if tag=='wall' else road.name]['sha256'],'authored_offset_m':.00035}
(r/'evidence/conforming-original-triangles.json').write_text(json.dumps({'asset':'M-WATER_LEAK-003 Calder damp trail','receiver_pivot_xyz_m':P.tolist(),'basis':'Exact triangle clipping and confirmed plane fit in original source geometry; offset 0.35mm. No effect physics or edits to original donors.','parts':finds},indent=2)+'\n')
print({k:(v['triangles'],v['local_bounds_m']) for k,v in finds.items()})
