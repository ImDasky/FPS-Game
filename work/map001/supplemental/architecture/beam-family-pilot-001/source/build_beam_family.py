from pathlib import Path
import hashlib,sys,time,json,importlib.util,math
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
D=Path(__file__).resolve().parents[1];Kp,hp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/beam-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha']and sha(hp)==R['height_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K);H=gaussian_filter(np.asarray(Image.open(hp),float)/65535,1.,mode='wrap');med=float(np.median(H))
L=4.;bot=.0001;top=.1828
def add(m,name,p,z0,z1,tile):
 t=K.Mesh(name);K.extrude(t,name,p,z0,z1,lambda z,x,y:(x,y,z));m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,name)
def sweep_cast(m,near):
 # A continuous closed physically shaped beam; both source end profiles exact. Source-derived relief on broad side only, fades to end datum and upper/lower mating planes.
 p=[(-.140,bot),(.140,bot),(.156,.016),(.156,.035),(.144,.049),(.144,.082),(.144,.116),(.144,.164),(.156,.176),(.149,top),(-.149,top),(-.156,.176),(-.144,.164),(-.144,.116),(-.144,.082),(-.144,.049),(-.156,.035),(-.156,.016)]
 if not near:p=[p[i]for i in [0,1,2,3,4,7,8,9,10,11,12,15,16,17]]
 p=np.asarray(p,float);n=len(p);z=np.linspace(0,L,35 if near else 8);vv=[];arc=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1))];uv=[];f=[];sm=[]
 for zz in z:
  for x,y in p:
   amp=0.
   if near and abs(abs(x)-.144)<1e-9 and .08<y<.12:
    edge=min(zz,L-zz);w=np.clip(edge/.10,0,1);amp=float(K.sample(H,np.array([[zz/1.4+.17,y/1.4+(.36 if x>0 else .64)]]))[0]-med)*.004*w*w*(3-2*w)
   vv.append([x+math.copysign(amp,x)if amp>=0 else x-math.copysign(-amp,x),y,zz])
 for j in range(len(z)-1):
  for i in range(n):
   k=(i+1)%n;a=j*n+i;b=j*n+k;c=(j+1)*n+k;d=(j+1)*n+i
   f.extend([[a,b,c],[a,c,d]]);u=np.array([[arc[i],z[j]],[arc[i+1],z[j]],[arc[i+1],z[j+1]],[arc[i],z[j+1]]])/1.4;uv.extend([u[[0,1,2]],u[[0,2,3]]]);sm.extend([1+i]*2)
 # Actual closed endpoint cap; source profile is star-shaped around central point.
 for j,rev in [(0,True),(len(z)-1,False)]:
  center=np.array([0.,.090]);ci=len(vv);vv.append([*center,z[j]])
  for i in range(n):
   k=(i+1)%n;assert np.cross(p[i]-center,p[k]-center)>1e-9
   if rev:f.append([ci,j*n+k,j*n+i]);uv.append(np.asarray([center,p[k],p[i]])/1.4)
   else:f.append([ci,j*n+i,j*n+k]);uv.append(np.asarray([center,p[i],p[k]])/1.4)
   sm.append(0)
 m.add(vv,f,uv,sm,'actual_closed_cast_span_profile_with_true_sampled_concrete_face_relief' if near else 'closed_cast_far_span_true_arris')
def beveled(w,y0,y1,b):
 return [(-w+b,y0),(w-b,y0),(w,y0+b),(w,y1-b),(w-b,y1),(-w+b,y1),(-w,y1-b),(-w,y0+b)]
def save(m,p,mat,col):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original static modular game art span; metres; no real structural engineering.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c,'material':mat,'collision':col}
for a in R['assets']:
 t=time.monotonic();id=a['id'];n=a['name'];out=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';out.mkdir(parents=True);roles={}
 def role(k,m,mat,col=False):roles[k]=save(m,out/('SM_URB_'+n+k+'_'+id[-3:]+'.obj'),mat,col)
 for near in [True,False]:
  m=K.Mesh('span')
  if a['kind']=='cast':sweep_cast(m,near)
  elif a['kind']=='wood':
   # Grain direction along long Z (V of extrusion); real bevel and full shape, lower seating shoe is separate.
   q=beveled(.135,.0200,top,.006 if near else .004);add(m,'closed_timber_lintel_beveled_long_grain',q,0,L,.8)
  else:
   # Single I-profile with physically open side cavities and rounded root facets. Near and Far differ in root transition only.
   q=[(-.150,bot),(.150,bot),(.150,.020),(.142,.026),(.035,.026),(.027,.030),(.024,.039),(.024,.145),(.027,.153),(.035,.157),(.142,.157),(.150,.163),(.150,top),(-.150,top),(-.150,.163),(-.142,.157),(-.035,.157),(-.027,.153),(-.024,.145),(-.024,.039),(-.027,.030),(-.035,.026),(-.142,.026),(-.150,.020)]
   if not near:q=[q[i]for i in [0,1,2,3,4,6,7,9,10,11,12,13,14,15,16,18,19,21,22,23]]
   add(m,'true_closed_rolled_I_profile_open_side_voids',q,0,L,.064)
  role('Near'if near else'Far',m,{'cast':'cast','wood':'wood','steel':'coat'}[a['kind']],not near)
 if a['kind']=='wood':
  m=K.Mesh('shoes')
  # Closed physical U return open at top, separate dark metal art at both 400mm ends.
  q=[(-.151,bot),(.151,bot),(.151,.068),(.135,.068),(.135,.020),(-.135,.020),(-.135,.068),(-.151,.068)]
  for lo,hi,label in [(0,.40,'near'),(3.60,4,'far')]:add(m,'actual_separate_returned_end_shoe_'+label,q,lo,hi,.064)
  role('Shoes',m,'coat',True)
 if a['kind']=='steel':
  m=K.Mesh('plates');q=beveled(.157,bot,top,.002)
  for lo,hi,label in [(0,.018,'near'),(3.982,4,'far')]:add(m,'actual_separate_end_closure_art_'+label,q,lo,hi,.064)
  role('Plates',m,'coat',True)
 fn='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n';cols={}
 for k,r in roles.items():
  s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["mats"][r["material"]]}" id="M{k}"]\n'
  if r['collision']:
   cols[k]=f'COL_URB_{n}{k}_{id[-3:]}.tres';s+=f'[ext_resource type="Shape3D" path="{cols[k]}" id="C{k}"]\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/datum = "Nominal 4m span length +Z, centre X0, nominal underside Y0. Beam art role only."\nmetadata/role = "{a["description"]}"\n'
 for k,r in roles.items():
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
  if k in ['Near','Far']:s+=f'visibility_range_{"end"if k=="Near"else"begin"} = 12.0\n'
 s+='[node name="ActualMeshCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 for k,r in cols.items():s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualMeshCollision"]\nshape = ExtResource("C{k}")\n'
 (out/fn).write_text(s);g={'recipe':a,'roles':roles,'prefab':fn,'prefab_sha256':sha(out/fn),'collision_outputs':cols,'generation_seconds':time.monotonic()-t};(out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(id,g['generation_seconds'],[(k,r['triangles'])for k,r in roles.items()])
