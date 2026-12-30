from pathlib import Path
import hashlib,json,sys,time,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/frame-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K)
W=R['width'];H=R['height']
def add(m,n,p,lo,hi,xf,tile):
 t=K.Mesh(n);K.extrude(t,n,p,lo,hi,xf);m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile,t.sm,n)
def miter_U(m,n,p,tile):
 add(m,n+'_left_actual_miter',p,0,H,lambda d,q,z:(q,d*(H-q)/H,z),tile)
 add(m,n+'_right_actual_miter',p,0,H,lambda d,q,z:(W-q,d*(H-q)/H,z),tile)
 add(m,n+'_head_actual_miter',p,0,W,lambda d,q,z:(q+d*(W-2*q)/W,H-q,z),tile)
def box(m,n,x0,x1,y0,y1,z0,z1,tile,bev=0):
 b=bev
 p=[(x0+b,z0),(x1-b,z0),(x1,z0+b),(x1,z1-b),(x1-b,z1),(x0+b,z1),(x0,z1-b),(x0,z0+b)]if b else [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
 add(m,n,p,y0,y1,lambda y,x,z:(x,y,z),tile)
def save(m,p,mat,collision):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True);assert not p.exists()
 with p.open('w')as f:
  f.write('# Original static doorway artwork, metres; mesh source editable, no operational hardware.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c,'material':mat,'collision':collision}
def gen(a):
 n=a['name'];id=a['id'];out=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';out.mkdir(parents=True);roles={}
 def role(k,m,mat,col=False):roles[k]=save(m,out/('SM_URB_'+n+k+'_'+id[-3:]+'.obj'),mat,col)
 if a['kind']=='timber':
  for near in [True,False]:
   # Rear casing sits only in original 75mm wider shoulder. Front casing overlaps shell by 46mm outward, direct frame seat is 0.25mm embedded.
   p=[(-.046,-.022),(-.042,-.025),(-.007,-.025),(.010,-.013),(.017,-.008),(.018,0),(.017,.055),(.024,.055),(.024,.073),(.017,.073),(.018,.142),(.012,.151),(.009,.158),(-.005,.163),(-.014,.170),(-.040,.177),(-.046,.172),(-.046,.151),(-.00025,.150),(-.00025,0),(-.046,-.001)]
   if not near:p=[p[i]for i in [0,2,4,5,7,8,9,10,11,13,15,16,17,18,19,20,21]]
   m=K.Mesh('wood');miter_U(m,'lengthwise_timber_integral_lining_and_stepped_architraves',p,.8);role('Near'if near else'Far',m,'wood',not near)
 elif a['kind']=='stone':
  m=K.Mesh('backing');miter_U(m,'continuous_cast_reveal_and_mortar_backing',[(-.00025,0),(.024,0),(.024,.150),(-.00025,.150)],1.4);role('Backing',m,'cast',True)
  for near in [True,False]:
   p=[(-.040,.149),(-.040,.196),(-.034,.203),(-.027,.206),(.023,.206),(.029,.198),(.029,.151),(.024,.150),(-.00025,.150)]
   if not near:p=[p[i]for i in [0,1,2,4,5,6,7,8]]
   m=K.Mesh('stone')
   Y=[0,.43,.91,1.39,1.86,2.191]
   for j in range(len(Y)-1):
    lo=Y[j]+(.002 if j else 0);hi=Y[j+1]-(.002 if j<len(Y)-2 else 0)
    add(m,'separate_dressed_left_course_'+str(j),p,lo,hi,lambda y,q,z:(q,y,z),2.)
    add(m,'separate_dressed_right_course_'+str(j),p,lo,hi,lambda y,q,z:(W-q,y,z),2.)
   # Actual header lower face 2.195m; physical 4mm joint from top jamb to header. Independent non-mitered stone lintel.
   add(m,'separate_true_stone_lintel',p,-.04,W+.04,lambda x,q,z:(x,H-q,z),2.)
   role('Near'if near else'Far',m,'stone',not near)
 else:
  for near in [True,False]:
   p=[(-.031,-.015),(-.028,-.018),(.015,-.018),(.021,-.011),(.021,.055),(.024,.058),(.024,.073),(.021,.076),(.021,.144),(.018,.152),(.012,.159),(-.025,.169),(-.031,.165),(-.031,.151),(-.00025,.150),(-.00025,0),(-.031,-.001)]
   if not near:p=[p[i]for i in [0,2,3,4,5,6,7,8,9,11,12,13,14,15,16]]
   m=K.Mesh('coat');miter_U(m,'extruded_commercial_perimeter_return',p,.064)
   # Fixed sidelight solid mullion and actual lower opaque kick plate, separate from open moving space.
   box(m,'full_height_projecting_mullion',.290,.334,0,2.20,.065,.131,.064,.003 if near else .001)
   box(m,'fixed_opaque_sidelight_kick_panel',.024,.290,0,.292,.079,.113,.064,.001)
   role('Near'if near else'Far',m,'coat',not near)
  # Six millimetre separate physical pane, 2mm seat into paired fixed gasket. Open portal beyond mullion never filled.
  m=K.Mesh('pane');box(m,'static_sidelight_glass',.026,.288,.294,2.198,.096,.102,1.,0);role('Pane',m,'glass',True)
  m=K.Mesh('seal')
  for j,(x0,x1,y0,y1) in enumerate([(.022,.028,.292,2.2),(.286,.292,.292,2.2),(.028,.286,.290,.296),(.028,.286,2.196,2.202)]):
   box(m,'real_fixed_glazing_seat_'+str(j),x0,x1,y0,y1,.093,.105,.064,0)
  role('Seal',m,'rubber',True)
 fn='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n'
 for i,(k,r)in enumerate(roles.items()):
  s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["mats"][r["material"]]}" id="M{k}"]\n'
  if r['collision']:s+=f'[ext_resource type="Shape3D" path="COL_URB_{n}{k}_{id[-3:]}.tres" id="C{k}"]\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/datum = "Lower-left finished floor of exact 1.248m by 2.224m rough doorway; +Z toward original storefront front."\nmetadata/role = "{a["description"]}"\n'
 for k,r in roles.items():
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
  if k in ('Near','Far'):s+=f'visibility_range_{"end" if k=="Near"else "begin"} = 12.0\n'
 s+='[node name="ActualShapeCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 cols={}
 for k,r in roles.items():
  if r['collision']:
   cols[k]=f'COL_URB_{n}{k}_{id[-3:]}.tres';s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualShapeCollision"]\nshape = ExtResource("C{k}")\n'
 (out/fn).write_text(s);return out,{'recipe':a,'roles':roles,'prefab':fn,'prefab_sha256':sha(out/fn),'collision_outputs':cols}
for a in R['assets']:
 t=time.monotonic();out,g=gen(a);g['generation_seconds']=time.monotonic()-t;(out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(a['id'],g['generation_seconds'],[(k,r['triangles'])for k,r in g['roles'].items()],flush=True)
