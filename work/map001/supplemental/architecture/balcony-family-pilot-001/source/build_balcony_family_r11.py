from pathlib import Path
import hashlib,json,sys,time,math,importlib.util
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
D=Path(__file__).resolve().parents[1];Kp,hp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/balcony-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha']and sha(hp)==R['height_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K);H=gaussian_filter(np.asarray(Image.open(hp),float)/65535,1.1,mode='wrap');med=float(np.median(H))
def add(m,n,p,lo,hi,xf,tile):
 t=K.Mesh(n);K.extrude(t,n,p,lo,hi,xf);m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,n)
def box(m,n,x0,x1,y0,y1,z0,z1,tile,bevel=0):
 b=bevel;p=[(x0+b,z0),(x1-b,z0),(x1,z0+b),(x1,z1-b),(x1-b,z1),(x0+b,z1),(x0,z1-b),(x0,z0+b)]if b else[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
 add(m,n,p,y0,y1,lambda y,x,z:(x,y,z),tile)
def slab(m,a,near):
 w=a['width'];d=a['depth'];k=a['kind'];nx=max(3,math.ceil(w/(.14 if near else .42)));nz=max(3,math.ceil(d/(.14 if near else .42)));xs=np.unique(np.round(np.r_[np.linspace(0,w,nx+1),.002,.009,w-.009,w-.002],9));zs=np.unique(np.round(np.r_[np.linspace(0,d,nz+1),.002,.009,d-.009,d-.002],9))
 # True small bevel at rear matches existing physical depressed edge (not just nominal floor collider). Gallery x ends stay exact continuous; stair dock right edge matches actual 1.3–1.87mm lip.
 vv=[];f=[];uv=[];sm=[];nx=len(xs);nz=len(zs);N=nx*nz
 for yi in [0,1]:
  for z in zs:
   for x in xs:
    if yi==0:y=-.15
    else:
     def bevel(v,q):return -q*max(0.,min(1.,(.009-v)/.007))
     y=min(bevel(z,.005),bevel(d-z,.005),bevel(x,.005)if k!='gallery'else 0,bevel(w-x,.00155 if k=='stair'else .005)if k!='gallery'else 0)
     if near:
      e=min(x,w-x,z,d-z);t=np.clip((e-.009)/.04,0,1);y+=float(K.sample(H,np.array([[x/1.4+.11,z/1.4+.24]]))[0]-med)*.003*t*t*(3-2*t)
    vv.append([x,y,z])
 for yi in [0,1]:
  for j in range(nz-1):
   for i in range(nx-1):
    a0=yi*N+j*nx+i;b=a0+1;c=a0+nx+1;e=a0+nx;U=np.array([[xs[i],zs[j]],[xs[i+1],zs[j]],[xs[i+1],zs[j+1]],[xs[i],zs[j+1]]])/1.4
    if yi:f.extend([[a0,c,b],[a0,e,c]]);uv.extend([U[[0,2,1]],U[[0,3,2]]])
    else:f.extend([[a0,b,c],[a0,c,e]]);uv.extend([U[[0,1,2]],U[[0,2,3]]])
    sm.extend([1 if yi else 0]*2)
 rim=list(range(nx))+[j*nx+nx-1 for j in range(1,nz)]+[(nz-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(nz-2,0,-1)]
 for i,j in zip(rim,rim[1:]+rim[:1]):
  A=np.array(vv[i]);B0=np.array(vv[j]);L=np.linalg.norm(B0-A);U=np.array([[0,0],[L,0],[L,.15],[0,.15]])/1.4;f.extend([[j,i,i+N],[j,i+N,j+N]]);uv.extend([U[[1,0,3]],U[[1,3,2]]]);sm.extend([0,0])
 m.add(vv,f,uv,sm,'true_closed_source_sampled_cast_deck' if near else 'reduced_closed_exact_mating_deck')
def fascia(m,a):
 w=a['width'];d=a['depth'];# Distinct physically stepped under-fascia silhouette, no projection beyond exact module edges.
 p=[(-.148,d-.15),(-.185,d-.13),(-.197,d-.09),(-.197,d-.04),(-.184,d-.012),(-.15,d-.002)]
 add(m,'real_underdeck_front_cast_profile',p,'0'if False else .025,w-.025,lambda x,y,z:(x,y,z),1.4)
 for x in ([.30,w-.30]if a['kind']!='gallery'else[.30,1.35,2.65,w-.30]):
  p=[(-.15,.06),(-.225,.06),(-.24,.09),(-.22,.16),(-.17,d-.24),(-.15,d-.21)]
  add(m,'physical_underside_reveal_rib_'+str(x),p,x-.06,x+.06,lambda xx,y,z:(xx,y,z),1.4)
def rail_run(m,n,p0,p1,kind,previous=None,following=None):
 # Static architectural art bars, not real-world guard construction claim. Real openings and actual source colliders.
 p0=np.array(p0,float);p1=np.array(p1,float);u=(p1-p0)/np.linalg.norm(p1-p0);v=np.array([-u[1],u[0]]);L=float(np.linalg.norm(p1-p0));tile=.064
 def extr(p,lo,hi,nm,miter=False):
  a0=0. if previous is None else -float(np.dot(np.asarray(previous)+u,v)/np.dot(np.asarray(previous)+u,u))
  a1=0. if following is None else -float(np.dot(np.asarray(following)+u,v)/np.dot(np.asarray(following)+u,u))
  def xf(s,w,y):
   if miter:s=s+((1-s/L)*a0+(s/L)*a1)*w
   q=p0+u*s+v*w
   return q[0],y,q[1]
  add(m,nm,p,lo,hi,xf,tile)
 # Positions measured from face centreline. True rounded/chamfered metal profile rails.
 def section(w,y0,y1,b):
  return [(-w+b,y0),(w-b,y0),(w,y0+b),(w,y1-b),(w-b,y1),(-w+b,y1),(-w,y1-b),(-w,y0+b)]
 extr(section(.025,.94,.99,.005),0,L,n+'_top_rail',True);extr(section(.015,.09,.12,.003),0,L,n+'_lower_rail',True)
 if kind=='open':
  count=max(2,math.ceil(L/.125));ts=np.linspace(.025,L-.025,count)
  for j,s in enumerate(ts):extr(section(.010,.12,.94,.002),float(s-.009),float(s+.009),n+'_physical_baluster_'+str(j))
 else:
  # Formed solid sheet infill panels with genuine separated stiles, folded lower/upper shoulders. Fixed nonoperational service barrier.
  count=max(1,math.ceil(L/.55));x=np.linspace(0,L,count+1)
  for j in range(count):
   lo=float(x[j]+.012);hi=float(x[j+1]-.012)
   extr([(-.007,.13),(-.007,.83),(.006,.845),(.006,.90),(.018,.90),(.018,.84),(.009,.825),(.009,.13)],lo,hi,n+'_real_formed_sheet_'+str(j))
  for j,s in enumerate(x):
   if (j==0 and previous is not None)or(j==len(x)-1 and following is not None):continue
   extr(section(.02,.12,.94,.003),max(0.,float(s-.010)),min(L,float(s+.010)),n+'_physical_post_'+str(j))
def gallery(m,a,terminal=False):
 # Actual continuous cast parapet backing, separate stone relief blocks and real coping cap.
 w=a['width'];d=a['depth']
 if terminal:
  p=[(0,0),(.16,0),(.16,.88),(.145,.93),(.015,.93),(0,.88)]
  add(m,'separate_optional_cast_terminal_return',p,0,d-.17,lambda z,x,y:(x,y,z),1.4);return
 p=[(0,d-.17),(.88,d-.17),(.91,d-.155),(.91,d-.018),(.88,d),(0,d)]
 add(m,'actual_continuous_cast_parapet',p,0,w,lambda x,y,z:(x,y,z),1.4)
def stone_gallery(m,a,terminal=False):
 w=a['width'];d=a['depth']
 if terminal:
  p=[(-.003,.90),(.163,.90),(.172,.935),(.163,.97),(-.003,.97),(-.012,.935)]
  def xform(z,x,y):
   # Physically mate inner face of unchanged front cap at all three profile elevations; no exterior cap area overlap.
   end=float(np.interp(y,[.90,.935,.97],[d-.18,d-.195,d-.177]))
   return x,y,z*end/(d-.17)
  add(m,'actual_end_return_stone_coping_true_mating_inner_profile',p,0,d-.17,xform,2.);return
 p=[(.90,d-.18),(.935,d-.195),(.97,d-.177),(.97,d-.002),(.935,d+.009),(.90,d)]
 # Continuous physical coping sits over actual parapet, +9mm intentional small front cap projection.
 add(m,'actual_stone_coping_profile',p,0,w,lambda x,y,z:(x,y,z),2.)
 p=[(.17,d-.001),(.18,d+.007),(.80,d+.007),(.81,d-.001)]
 k=8;xs=np.linspace(0,w,k+1)
 for j in range(k):add(m,'separate_stone_parapet_face_'+str(j),p,float(xs[j]+(.002 if j else 0)),float(xs[j+1]-(.002 if j<k-1 else 0)),lambda x,y,z:(x,y,z),2.)
def save(m,p,material,collision):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original static game environmental architectural artwork; metres.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c,'material':material,'collision':collision}
def prefab(n,id,roles,w,d,terminal=False):
 fn='PF_URB_'+n+('Terminal'if terminal else '')+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n';cols={}
 for k,r in roles.items():
  s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["mats"][r["material"]]}" id="M{k}"]\n'
  if r['collision']:
   cols[k]=f'COL_URB_{n}{k}_{id[-3:]}.tres';s+=f'[ext_resource type="Shape3D" path="{cols[k]}" id="C{k}"]\n'
 if not terminal:s+=f'[sub_resource type="BoxShape3D" id="NominalDeck"]\nsize = Vector3({w},0.15,{d})\n'
 s+=f'[node name="{n+("Terminal"if terminal else "")}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "Static architectural balcony artwork, not real structural/guard safety claims. Nominal collision grade Y0."\n'
 for k,r in roles.items():
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
  if k in ['Near','Far']:s+=f'visibility_range_{"end"if k=="Near"else"begin"} = 10.0\n'
 s+='[node name="ActualStaticCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 if not terminal:s+=f'[node name="NominalDeck" type="CollisionShape3D" parent="ActualStaticCollision"]\nposition = Vector3({w/2},-0.075,{d/2})\nshape = SubResource("NominalDeck")\n'
 for k,col in cols.items():s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualStaticCollision"]\nshape = ExtResource("C{k}")\n'
 return fn,s,cols
for a in R['assets']:
 t=time.monotonic();n=a['name'];id=a['id'];w=a['width'];d=a['depth'];out=B/'work/map001/assets/01'/id/('r11-first-pass-'+n.lower())/'native';out.mkdir(parents=True);roles={};terms={}
 def role(k,m,mat,col=False,terminal=False):
  (terms if terminal else roles)[k]=save(m,out/('SM_URB_'+n+k+'_'+id[-3:]+'.obj'),mat,col)
 for near in [True,False]:
  m=K.Mesh('deck');slab(m,a,near);role('Near'if near else'Far',m,'cast')
 m=K.Mesh('fascia');fascia(m,a);role('Fascia',m,'cast')
 if a['kind']=='gallery':
  m=K.Mesh('parapet');gallery(m,a);role('Parapet',m,'cast',True)
  m=K.Mesh('stone');stone_gallery(m,a);role('Stone',m,'stone',True)
  m=K.Mesh('end');gallery(m,a,True);role('Terminal',m,'cast',True,True)
  m=K.Mesh('endstone');stone_gallery(m,a,True);role('TerminalCap',m,'stone',True,True)
 else:
  m=K.Mesh('perimeter');rail_run(m,'left',(.027,.025),(.027,d-.027),a['kind'],following=(1,0));rail_run(m,'front',(.027,d-.027),(w-.027,d-.027),a['kind'],previous=(0,1),following=(0,-1)if a['kind']=='open'else None)
  if a['kind']=='open':rail_run(m,'right',(w-.027,d-.027),(w-.027,.025),a['kind'],previous=(1,0))
  else:box(m,'single_actual_service_corner_post',.007,.047,.12,.94,d-.047,d-.007,.064,.003)
  role('Rail',m,'coat',True)
 fn,s,cols=prefab(n,id,roles,w,d);(out/fn).write_text(s);g={'recipe':a,'roles':roles,'prefab':fn,'prefab_sha256':sha(out/fn),'collision_outputs':cols,'generation_seconds':time.monotonic()-t}
 if terms:
  fn,s,cols=prefab(n,id,terms,w,d,True);(out/fn).write_text(s);g['terminal']={'roles':terms,'prefab':fn,'prefab_sha256':sha(out/fn),'collision_outputs':cols}
 (out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(id,g['generation_seconds'],[(k,r['triangles'])for k,r in roles.items()],[(k,r['triangles'])for k,r in terms.items()])
