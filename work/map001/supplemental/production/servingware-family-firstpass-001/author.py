"""Three original wheel-profiled, dimensioned ceramic dressing prop drafts.
Rook source material is referenced, not copied; all profile coordinates mm, +Y up.
Native output is editable Wavefront OBJ, no external mesh or stochastic noise.
"""
import math, json, hashlib, pathlib, itertools
import numpy as np
from collections import Counter, defaultdict, deque
ROOT=pathlib.Path(__file__).resolve().parent
HOST=ROOT/'host'
# Each closed section runs underside centre -> raised dry seating ring -> exterior
# -> rounded rim -> interior bowl wall/floor. Distinct use; not scale variants.
# Pair four profile-role delimiters: first glazed exterior row, first inner row,
# and pole caps. Actual dimensions all listed; far preserves critical seats and lips.
PROFILE={
 'C-PLATE_CUP_BOTTLE-002':{
  'name':'AlderwickDinnerPlate','purpose':'Broad individual dinner plate, gently raised rolled rim and dry annular underside seat.',
  'section':[(0,5.8),(27,5.8),(52,5.6),(61,4.5),(64,2.4),(65.5,.65),(67,0),(73,0),(75,.65),(76,2.25),(79,4.8),(88,6.4),(102,9.6),(116,14.0),(126.5,19.1),(131,22.2),(133,24.1),(133.6,25.5),(133.1,26.6),(132,27.0),(130.6,26.8),(129.1,25.65),(124.8,23.0),(116,18.65),(106,14.5),(94,11.65),(80,10.1),(59,9.1),(31,8.8),(0,8.8)],
  'outer':10,'inner':19,'bands':(88,44),'skip_far':[1,2,11,12,14,17,20,23,25,28],
  'ellipse':.0018,'lip_wobble':.19,'lip_y':19,'spout':0,'seat_probe_r':70,'rim_height':27,'inside_floor':8.8,
  'outer_mode':'cream','lod':2.7,'cull':18,
 },
 'C-PLATE_CUP_BOTTLE-003':{
  'name':'MarlwickSoupBowl','purpose':'Deep individual soup bowl with more vertical curvature, recessed dry foot and continuous hollow circular interior.',
  'section':[(0,4.2),(19,4.2),(28.1,3.9),(31,2.1),(32.5,.55),(33.2,0),(37.2,0),(38,.6),(39,2.1),(40.7,4.5),(45,7.1),(52,11.8),(59,18.0),(65.5,25.5),(71.4,34.4),(76.3,44.4),(80.1,53.4),(81.8,58.4),(82.1,60.0),(81.6,61.0),(80.4,61.5),(79,61.3),(77.75,60.2),(77.1,58.2),(74.8,52),(70.2,42.6),(64.9,34.6),(58,25.8),(50,18.4),(43,13.6),(36,10.6),(28,9.2),(18,8.8),(0,8.8)],
  'outer':9,'inner':20,'bands':(80,40),'skip_far':[1,2,10,12,14,16,18,21,24,26,28,30,32],
  'ellipse':.0022,'lip_wobble':.23,'lip_y':54,'spout':0,'seat_probe_r':35,'rim_height':61.5,'inside_floor':8.8,
  'outer_mode':'celadon','lod':2.5,'cull':18,
 },
 'C-PLATE_CUP_BOTTLE-004':{
  'name':'SedgewickWaterCarafe','purpose':'Tall handleless narrow-neck ceramic carafe with sculpted shoulder and subtle lifted pouring lip, distinct narrow hollow bottle mouth.',
  'section':[(0,5.2),(19,5.2),(32,4.7),(40,3.6),(43,1.5),(45.2,0),(49.2,0),(50.5,.6),(51.4,2.35),(52.3,4.55),(54.7,11),(58.1,24),(60.3,46),(60.6,70),(59.2,91),(55.2,110),(48.3,128),(39,142),(30.3,153),(25,163),(24.2,172),(24.8,180),(27.3,187),(30,190.4),(30.8,192),(30.2,193.2),(29.1,193.65),(27.6,193.2),(26.8,191.95),(25.8,189.15),(23.2,184),(20.6,177),(20.1,170),(21.6,162),(26.0,154),(34.5,144),(43.9,129),(50.7,110),(54.6,91),(55.2,70),(55.0,47),(53.1,24),(49.2,14),(43,10.7),(33,10.0),(18,9.7),(0,9.7)],
  'outer':9,'inner':26,'bands':(72,36),'skip_far':[1,2,10,12,14,16,18,20,22,24,28,30,32,34,36,38,40,42,44],
  'ellipse':.002,'lip_wobble':.22,'lip_y':185,'spout':2.8,'seat_probe_r':47,'rim_height':196.45,'inside_floor':9.7,
  'outer_mode':'celadon','lod':2.85,'cull':18,
 },
}
def seginter(a,b,c,d):
 def orient(x,y,z):return np.cross(np.asarray(y)-x,np.asarray(z)-x)
 return orient(a,b,c)*orient(a,b,d)<-1e-9 and orient(c,d,a)*orient(c,d,b)<-1e-9
def make_geometry(key,pr,lod):
 p0=pr['section'];keep=list(range(len(p0))) if lod=='Near' else [i for i in range(len(p0)) if i not in pr['skip_far']]
 p=[p0[i] for i in keep];N=pr['bands'][lod=='Far'];A=2*math.pi/N
 assert p[0][0]==p[-1][0]==0 and all(r>=0 and h>=0 for r,h in p)
 for i,(a,b) in enumerate(zip(p,p[1:])):
  for j,(c,d) in enumerate(zip(p,p[1:])):
   if j>i+1: assert not seginter(a,b,c,d),(key,lod,'crossed profile',i,j)
 V=[];F=[];UV=[];idx={};facesect=[]
 def point(j,i):
  r,y=p[j];i%=N;i=0 if r==0 else i;k=(j,i)
  if k in idx:return idx[k]
  t=A*i
  # Wheel irregularity is a smooth sub-mm ellipse/lip waviness, not random noise.
  R=r*(1+pr['ellipse']*math.cos(2*t+.52))
  lipw=max(0,min(1,(y-pr['lip_y'])/max(1,pr['rim_height']-pr['lip_y'])))
  spout=pr['spout']*(max(0,math.cos(t+math.pi/2))**8)
  if pr['spout'] and lipw>0:R+=.65*lipw*spout
  Y=y+lipw*(pr['lip_wobble']*math.sin(t-.38)+spout)
  idx[k]=len(V);V.append((R*.001,Y*.001,R*math.sin(t)*.001));V[-1]=(R*math.cos(t)*.001,Y*.001,R*math.sin(t)*.001)
  return idx[k]
 # Original mug atlas is intentionally role-specific. Use guarded original cream
 # interior and celadon body blank, and dry unglazed foot (never its original mark,
 # handle meniscus or exterior stripes). No claim of final texel density or clone
 # avoidance until normal optical review. No source texture is rewritten.
 def uv(j,i,section,cap=False):
  r,y=p[j];t=A*i
  if cap:
   # Explicit planar pole charts, separate at real underside/interior boundary.
   cx,cy,s=(.948,.50,.00039) if section=='foot' else (.70,.50,.00044)
   return (cx+s*r*math.cos(t),cy+s*r*math.sin(t))
  if section=='foot':
   v=.32+.34*(y/9.5);return (.935+.045*i/N,v)
  if section=='outside' and pr['outer_mode']=='celadon':
   # Main mug transfer, root deposits, dimples and stripes are outside this guarded source rectangle.
   return (.205+.103*i/N,.31+.25*y/pr['rim_height'])
  return (.637+.129*i/N,.07+.86*y/pr['rim_height'])
 # For nonpole ring surface charts use section arc length rather than height alone
 # (flat plate zones would otherwise yield degenerate UVs).
 arc=[0]
 for a,b in zip(p,p[1:]):arc.append(arc[-1]+math.dist(a,b))
 groups={}
 for j in range(len(p)-1):
  name='foot' if keep[j]<pr['outer'] else ('outside' if keep[j]<pr['inner'] else 'inner')
  groups.setdefault(name,[]).append(j)
 ranges={name:(arc[min(js)],arc[max(js)+1]) for name,js in groups.items()}
 def strip_uv(j,i,s):
  lo,hi=ranges[s];q=(arc[j]-lo)/(hi-lo)
  if s=='foot':return (.935+.045*i/N,.30+.39*q)
  if s=='outside' and pr['outer_mode']=='celadon':return (.205+.103*i/N,.31+.25*q)
  return (.637+.129*i/N,.07+.86*q)
 def add(ids,uvs,sect):
  if len(set(ids))!=3:return
  F.append(tuple(ids));UV.append(tuple(uvs));facesect.append(sect)
 for s,js in groups.items():
  for j in js:
   cap=p[j][0]==0 or p[j+1][0]==0
   for i in range(N):
    inds=[point(j,i),point(j+1,i),point(j+1,i+1),point(j,i+1)]
    coords=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
    uvs=[uv(a,b,s,True) if cap else strip_uv(a,b,s) for a,b in coords]
    add(inds[:3],uvs[:3],s);add([inds[0],inds[2],inds[3]],[uvs[0],uvs[2],uvs[3]],s)
 v=np.asarray(V);f=np.asarray(F)
 vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];UV=[z[::-1] for z in UV];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);areas=np.linalg.norm(n,axis=1);assert np.min(areas)>1e-10
 calc_uv=np.asarray(UV);ua=np.abs(np.cross(calc_uv[:,1]-calc_uv[:,0],calc_uv[:,2]-calc_uv[:,0]));assert np.min(ua)>1e-10
 incidence=defaultdict(list)
 for fi,row in enumerate(f):
  for a,b in zip(row,np.roll(row,-1)):incidence[tuple(sorted((a,b)))].append((fi,a<b))
 assert all(len(x)==2 and x[0][1]!=x[1][1] for x in incidence.values())
 assert len(v)-len(incidence)+len(f)==2
 normals=np.zeros_like(v)
 for fi,row in enumerate(f):
  for i,index in enumerate(row):
   a=v[row[(i+1)%3]]-v[index];b=v[row[(i+2)%3]]-v[index]
   ang=math.acos(np.clip(a@b/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1))
   normals[index]+=n[fi]/areas[fi]*ang
 normals/=np.linalg.norm(normals,axis=1,keepdims=True)
 # Quantized export validity is verified again by the actual native importer.
 pool={};uu=[];indexes=[]
 for row in UV:
  rr=[]
  for x in row:
   x=tuple(round(c,8) for c in x)
   if x not in pool:pool[x]=len(uu)+1;uu.append(x)
   rr.append(pool[x])
  indexes.append(rr)
 out=HOST/'Map001/Props'/key/'meshes'/f"SM_{pr['name']}_{lod}.obj";out.parent.mkdir(parents=True,exist_ok=True)
 fmt=lambda x:' '.join(f'{i:.8f}'.rstrip('0').rstrip('.') if i else '0' for i in x)
 with out.open('w') as o:
  o.write(f"# Original ceramic physical shell, editable, +Y up. {key} {lod}\no {pr['name']}_{lod}\n")
  for x in v:o.write('v '+fmt(x)+'\n')
  for x in uu:o.write('vt '+fmt(x)+'\n')
  for x in normals:o.write('vn '+fmt(x)+'\n')
  for row,uvrow in zip(f,indexes):o.write('f '+' '.join(f'{i+1}/{u}/{i+1}' for i,u in zip(row,uvrow))+'\n')
 return {'asset_id':key,'lod':lod,'source_file':str(out.relative_to(HOST)),'bounds_m':[v.min(0).tolist(),v.max(0).tolist()],'triangles':len(f),'vertices':len(v),'physical_volume_cm3':float(vol*1e6),'closed_oriented_edges':len(incidence),'Euler':2,'section_segments':len(p)-1,'nonzero_source_uv_min_area2':float(ua.min()),'nonzero_source_mesh_min_area2_m2':float(areas.min()),'profile_intersections':0,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'bytes':out.stat().st_size,'material_zone_triangles':dict(Counter(facesect))}
def scene(key,pr):
 out=HOST/'Map001/Props'/key/f"{key}.tscn"
 out.write_text(f'''[gd_scene load_steps=4 format=3]
[ext_resource type="ArrayMesh" path="meshes/SM_{pr['name']}_Near.obj" id="n"]
[ext_resource type="ArrayMesh" path="meshes/SM_{pr['name']}_Far.obj" id="f"]
[ext_resource type="Material" path="../C-PLATE_CUP_BOTTLE-001/RookStoneware.tres" id="m"]
[node name="{pr['name']}" type="Node3D"]
metadata/asset_id = "{key}"
metadata/placement = "Decorative static tabletop dressing, annular dry foot Y=0; no character collision or pickup."
metadata/approval = "First pass; actual standalone native source checks only. Optical, environment and full acceptance held."
[node name="Near" type="MeshInstance3D" parent="."]
mesh = ExtResource("n")
material_override = ExtResource("m")
visibility_range_end = {pr['lod']}
[node name="Far" type="MeshInstance3D" parent="."]
mesh = ExtResource("f")
material_override = ExtResource("m")
visibility_range_begin = {pr['lod']}
visibility_range_end = {float(pr['cull'])}
''')
if __name__=='__main__':
 import warnings
 warnings.filterwarnings('ignore',category=DeprecationWarning)
 rows=[]
 for k,p in PROFILE.items():
  for lod in ['Near','Far']:rows.append(make_geometry(k,p,lod))
  scene(k,p)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROFILE,'results':rows},indent=2)+'\n')
 print([(r['asset_id'],r['lod'],r['triangles'],r['bytes']) for r in rows])
