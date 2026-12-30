from pathlib import Path
import hashlib,json,sys,time,math,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];Kp,B=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/door-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(Kp)==R['kernel_sha'];s=importlib.util.spec_from_file_location('K',Kp);K=importlib.util.module_from_spec(s);s.loader.exec_module(K)
X0,X1=R['leaf_width'];Z0,Z1=R['leaf_depth'];W=1.248;H=2.224
def add(m,n,p,lo,hi,xf,tile,phase=(0,0)):
 t=K.Mesh(n);K.extrude(t,n,p,lo,hi,xf);m.add(t.v,t.f,np.asarray(t.uv)*1.4/tile+phase,t.sm,n)
def ext(m,n,p,axis,lo,hi,tile=1.,phase=(0,0)):
 xf={'x':lambda x,y,z:(x,y,z),'y':lambda y,x,z:(x,y,z),'z':lambda z,x,y:(x,y,z)}[axis];add(m,n,p,lo,hi,xf,tile,phase)
def box(m,n,x0,x1,y0,y1,z0,z1,tile=1.,bev=0.,phase=(0,0)):
 b=bev;p=[(x0+b,z0),(x1-b,z0),(x1,z0+b),(x1,z1-b),(x1-b,z1),(x0+b,z1),(x0,z1-b),(x0,z0+b)]if b else[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
 ext(m,n,p,'y',y0,y1,tile,phase)
def miter_U(m,n,p):
 add(m,n+'_left_exact_miter',p,0,H,lambda d,q,z:(q,d*(H-q)/H,z),.064)
 add(m,n+'_right_exact_miter',p,0,H,lambda d,q,z:(W-q,d*(H-q)/H,z),.064)
 add(m,n+'_head_exact_miter',p,0,W,lambda d,q,z:(q+d*(W-2*q)/W,H-q,z),.064)
def polyrect(rect,b=.001):
 x0,y0,x1,y1=rect;return np.array([[x0+b,y0],[x1-b,y0],[x1,y0+b],[x1,y1-b],[x1-b,y1],[x0+b,y1],[x0,y1-b],[x0,y0+b]])
def gasket(m,n,outer,inner,z0,z1):
 p=polyrect(outer,.0015);q=polyrect(inner,.001);N=8;rr=[(p,z0),(p,z1),(q,z1),(q,z0)];v=[(x,y,z)for a,z in rr for x,y in a];f=[];uv=[];sm=[]
 for j in range(4):
  k=(j+1)%4
  for i in range(N):
   h=(i+1)%N;A=j*N+i;B=j*N+h;C=k*N+h;E=k*N+i;Q=np.array(v)[[A,B,C,E]];U=Q[:,:2] if rr[j][1]==rr[k][1]else np.array([[0,0],[np.linalg.norm(Q[1]-Q[0]),0],[np.linalg.norm(Q[1]-Q[0]),abs(rr[k][1]-rr[j][1])],[0,abs(rr[k][1]-rr[j][1])]])
   f.extend([(A,B,C),(A,C,E)]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 m.add(v,f,uv,sm,n)
def pierced_leaf(m):
 y0=.006;y1=1.9857;hole=[.150,.270,1.098,1.840]
 def rrect(rect,z):x,y,X,Y=rect;return [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)]
 outer=lambda o,z:rrect([X0+o,y0+o,X1-o,y1-o],z);inner=lambda o,z:rrect([hole[0]+o,hole[1]+o,hole[2]-o,hole[3]-o],z)
 # Closed annular shell, physical outer chamfers and inner 3mm receiving reveal, not fake filled plane.
 rings=[outer(.0022,Z0),inner(0,Z0),inner(.003,Z0+.003),inner(.003,Z1-.003),inner(0,Z1),outer(.0022,Z1),outer(0,Z1-.0018),outer(0,Z0+.0018)]
 v=[q for ring in rings for q in ring];f=[];uv=[];sm=[]
 for j in range(len(rings)):
  k=(j+1)%len(rings)
  for i in range(4):
   h=(i+1)%4;A=j*4+i;B=j*4+h;C=k*4+h;E=k*4+i;Q=np.array(v)[[A,B,C,E]]
   if abs(Q[0,2]-Q[3,2])<1e-12:U=Q[:,:2]/.064
   else:
    L=np.linalg.norm(Q[1]-Q[0]);D0=np.linalg.norm(Q[3]-Q[0]);U=np.array([[0,0],[L,0],[L,D0],[0,D0]])/.064
   f.extend([(A,B,C),(A,C,E)]);uv.extend([U[[0,1,2]],U[[0,2,3]]]);sm.extend([0,0])
 m.add(v,f,uv,sm,'actual_closed_large_glazed_leaf_shell_true_kick_rail_and_opening')
def save(m,p,mat,col):
 u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original static decorative game door art, meter-scale dimensional closed source shapes.\n')
  for v in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in u:f.write('vt %.8f %.8f\n'%tuple(v))
  old=None
  for a,b,s in zip(m.f,ix.reshape(-1,3),m.sm):
   if s!=old:f.write('s '+(str(s)if s else'off')+'\n');old=s
   f.write('f '+' '.join(f'{i+1}/{j+1}'for i,j in zip(a,b))+'\n')
 return {'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'components':m.c,'material':mat,'collision':col}
for a in R['assets']:
 t=time.monotonic();n=a['name'];id=a['id'];out=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';out.mkdir(parents=True);roles={};reuse=[]
 def role(k,m,mat,col=False):roles[k]=save(m,out/('SM_URB_'+n+k+'_'+id[-3:]+'.obj'),mat,col)
 if a['kind']=='frame':
  p=[(-.030,-.018),(.008,-.018),(.008,.0533),(.024,.0533),(.024,.075),(.018,.075),(.018,.141),(.012,.151),(-.028,.169),(-.032,.165),(-.032,.151),(-.0003,.150),(-.0003,0),(-.030,-.001)]
  m=K.Mesh('frame');miter_U(m,'actual_physical_perimeter_with_leaf_rebate',p);role('Frame',m,'coat',True)
  m=K.Mesh('transom')
  for lo,hi,z0,z1,tag in [(.008,1.240,.006,.0533,'front'),(.024,1.224,.0533,.075,'stop'),(.018,1.230,.075,.130,'rear')]:
   box(m,'real_depth_profile_transom_'+tag,lo,hi,1.990,2.052,z0,z1,.064)
  role('Transom',m,'coat',True)
  m=K.Mesh('glass');ext(m,'actual_fixed_six_mm_upper_transom_glass',polyrect([.022,2.056,1.226,2.202]),'z',.096,.102,1.);role('Glass',m,'glass',True)
  m=K.Mesh('seal')
  for tag,z0,z1 in [('front',.093,.096),('back',.102,.105)]:gasket(m,'actual_transom_seal_'+tag,[.0178,2.0518,1.2302,2.2062],[.025,2.059,1.223,2.199],z0,z1)
  role('Gaskets',m,'seal')
 elif a['kind']=='planks':
  m=K.Mesh('core');box(m,'actual_closed_solid_backing_vertical_leaf',X0,X1,.006,2.212,.012,.045,.8,.001);role('Core',m,'wood')
  m=K.Mesh('boards');xs=np.linspace(X0,X1,11)
  for j in range(10):
   lo=xs[j]+(.002 if j==0 else .001);hi=xs[j+1]-(.002 if j==9 else .001)
   # Each broad board physically distinct; grain phase offsets select different source grain track, no random noise.
   for tag,z0,z1,ph in [('front',Z0,.0122,(.11+j*.073,.22+j*.137)),('rear',.0448,Z1,(.34+j*.061,.12+j*.113))]:
    box(m,'actual_physical_board_'+tag+'_'+str(j),lo,hi,.008,2.210,z0,z1,.8,.0012,ph)
  role('Boards',m,'wood')
  for tier in ['Near','Far']:reuse.append({'node':tier+'Pull','runtime_source':f'assets/map001/architecture/A-DOOR-001/WrenfordVeneerLeaf/SM_URB_WrenfordVeneerLeaf{tier}Pull_001.obj','material':'metal','tier':tier})
 else:
  m=K.Mesh('body');pierced_leaf(m);role('Body',m,'coat',True)
  m=K.Mesh('glass');ext(m,'actual_large_single_six_mm_pane',polyrect([.158,.278,1.090,1.832]),'z',.0258,.0318,1.);role('Glass',m,'glass',True)
  m=K.Mesh('seal')
  for tag,z0,z1 in [('front',.022,.0258),('rear',.0318,.0356)]:gasket(m,'actual_large_pane_edge_seal_'+tag,[.1528,.2728,1.0952,1.8372],[.162,.282,1.086,1.828],z0,z1)
  role('Gaskets',m,'seal')
  for tier in ['Near','Far']:reuse.append({'node':tier+'Pull','runtime_source':f'assets/map001/architecture/A-DOOR-004/RavenscourtUpperGlazedLeaf/SM_URB_RavenscourtUpperGlazedLeaf{tier}Pull_004.obj','material':'metal','tier':tier})
 fn='PF_URB_'+n+'_'+id[-3:]+'.tscn';s='[gd_scene format=3]\n';cols={}
 for k,r in roles.items():
  s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["materials"][r["material"]]}" id="M{k}"]\n'
  if r['collision']:cols[k]=f'COL_URB_{n}{k}_{id[-3:]}.tres';s+=f'[ext_resource type="Shape3D" path="{cols[k]}" id="C{k}"]\n'
 for r in reuse:
  p0=B/'host'/r['runtime_source'];r['actual_source_sha256']=sha(p0);s+=f'[ext_resource type="Mesh" path="res://{r["runtime_source"]}" id="{r["node"]}"]\n'
 if reuse:s+=f'[ext_resource type="Material" path="res://{R["materials"]["metal"]}" id="OriginalPullMaterial"]\n'
 if a['kind']=='planks':s+='[sub_resource type="BoxShape3D" id="NominalClosedLeaf"]\nsize = Vector3(1.225,2.206,0.045)\n'
 s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/role = "{a["description"]}"\n'
 for k,r in roles.items():
  s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
 for r in reuse:
  k=r['node'];s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("OriginalPullMaterial")\nvisibility_range_{"end"if r["tier"]=="Near"else"begin"} = 9.0\n'
 s+='[node name="ActualStaticCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
 if a['kind']=='planks':s+='[node name="NominalClosedLeaf" type="CollisionShape3D" parent="ActualStaticCollision"]\nposition = Vector3(0.624,1.109,0.02882)\nshape = SubResource("NominalClosedLeaf")\n'
 for k,r in cols.items():s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualStaticCollision"]\nshape = ExtResource("C{k}")\n'
 (out/fn).write_text(s);g={'recipe':a,'roles':roles,'original_pull_references':reuse,'prefab':fn,'prefab_sha256':sha(out/fn),'collision_outputs':cols,'generation_seconds':time.monotonic()-t};(out/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');print(id,g['generation_seconds'],[(k,r['triangles'])for k,r in roles.items()])
