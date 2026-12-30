"""Two distinctive original damaged board source candidates using reusable actual closed liners and corrugated paper geometry. Existing exact registered unprinted Harrow CC0 card materials referenced only; no texture substitute/copy. No optical test."""
from pathlib import Path
import hashlib,math,json,numpy as np,collections,os
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';stock='work/map001/assets/04/F-DAMAGED_CARDBOARD-002/r4/production/materials'
recipes=[
 {'asset_id':'F-DAMAGED_CARDBOARD-004','name':'Maplebank split corrugated divider','profile':'two_returns','use':'Detached asymmetric interior packaging divider with a flattened center strip and two opposing buckled paper returns, irregular torn tapered edge; not an open carton or flat produce end.','length_m':.134,'left_m':[-.068,-.076,-.074,-.073,-.065,-.061,-.055],'right_m':[.065,.075,.077,.069,.067,.057,.048],'rise_start_m':.028,'rise_end_m':.039,'waves':8},
 {'asset_id':'F-DAMAGED_CARDBOARD-005','name':'Hedgefold crushed carton corner return','profile':'single_corner','use':'Detached compact one-fold carton corner panel with broad seated foot and raised asymmetric broken side flap, original narrow carton remnant rather than packaging divider, whole open box or collapsed produce end.','length_m':.143,'left_m':[-.058,-.069,-.072,-.068,-.058,-.047,-.042],'right_m':[.067,.073,.066,.061,.055,.054,.037],'fold_slope':.13,'waves':7}]
gap=.00155;liner=.0005;corehalf=.00014;ampl=gap-corehalf;knots=np.linspace(0,1,7)
def ease(x):x=float(np.clip(x,0,1));return x*x*(3-2*x),6*x*(1-x)
def profile(s,t):
 if s['profile']=='two_returns':
  if t<.25: a,d=ease((.25-t)/.25);return s['rise_start_m']*a,-s['rise_start_m']*d/.25
  if t>.70:a,d=ease((t-.70)/.30);return s['rise_end_m']*a,s['rise_end_m']*d/.30
  return 0.,0.
 if t<=.5:return 0.,0.
 if t<2/3: k=s['fold_slope'];u=t-.5;return k/(2/6)*u*u,k/(1/6)*u
 k=s['fold_slope'];return k/12+k*(t-2/3),k
def coord(s,u,t,d):
 x=float(np.interp(t,knots,s['left_m']))+(float(np.interp(t,knots,s['right_m']))-float(np.interp(t,knots,s['left_m'])))*u
 y,dy=profile(s,t);z=(t-.5)*s['length_m'];slope=dy/s['length_m'];norm=np.array([0.,1.,-slope])/math.sqrt(1+slope*slope)
 return np.array([x,y+gap+liner,z])+norm*d,norm
def layer(s,role,u,t,side):
 if role=='Top':d=gap+liner*(1-side)
 elif role=='Bottom':d=-gap-liner*side
 else:d=ampl*math.cos(math.tau*s['waves']*u)+corehalf*(1-2*side)
 return coord(s,u,t,d)
def uv(s,u,t):
 # Metric UV registration to original Harrow bare interior 194.1×148mm crop; no fictional ink.
 x,_=coord(s,u,t,0.)
 return (.05+(x[0]+.078)/.1941,.015+t*s['length_m']/.148)
def mesh(s,role,n,m):
 V=[];F=[];T=[];classes=[]
 def idx(a,j,k):return a*(m+1)*(n+1)+j*(n+1)+k
 for side in [0,1]:
  for j in range(m+1):
   for k in range(n+1):V.append(layer(s,role,k/n,j/m,side)[0])
 def add(q,t,r,d):
  a,b,c=[V[i]for i in q];nv=np.cross(b-a,c-a)
  if np.dot(nv,d)<0:q=(q[0],q[2],q[1]);t=(t[0],t[2],t[1])
  F.append(q);T.append(t);classes.append(r)
 def quad(q,t,r,d):add(q[:3],t[:3],r,d);add((q[0],q[2],q[3]),(t[0],t[2],t[3]),r,d)
 for a in [0,1]:
  for j in range(m):
   for k in range(n):
    u,t=(k+.5)/n,(j+.5)/m;norm=coord(s,u,t,0.)[1]*(1 if a==0 else -1);q=(idx(a,j,k),idx(a,j,k+1),idx(a,j+1,k+1),idx(a,j+1,k));tex=tuple(uv(s,x/n,y/m)for x,y in [(k,j),(k+1,j),(k+1,j+1),(k,j+1)]);quad(q,tex,a,norm)
 per=[(0,k)for k in range(n)]+[(j,n)for j in range(m)]+[(m,k)for k in range(n,0,-1)]+[(j,0)for j in range(m,0,-1)]
 pts=np.array([V[idx(0,j,k)]for j,k in per]);l=np.r_[0,np.cumsum(np.linalg.norm(np.roll(pts,-1,axis=0)-pts,axis=1))];N=len(per)
 for a,(j,k)in enumerate(per):
  b=(a+1)%N;J,K=per[b];t=(j+J)/(2*m);slope=profile(s,t)[1]/s['length_m'];tang=np.array([0.,slope,1.])
  d=tang*(-1 if j==0 else 1)if j==J else np.array([1. if k==n else -1.,0.,0.])
  q=(idx(0,j,k),idx(0,J,K),idx(1,J,K),idx(1,j,k));th=liner if role!='Core'else corehalf*2;tex=((.125+l[a]/.1941,.22),(.125+l[a+1]/.1941,.22),(.125+l[a+1]/.1941,.22+th/.148),(.125+l[a]/.1941,.22+th/.148));quad(q,tex,2,d)
 v=np.array(V);f=np.array(F);norm=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(norm,axis=1)*.5;assert area.min()>1e-11
 edges=collections.Counter();ori=collections.Counter()
 for F0 in f:
  for a,b in zip(F0,np.roll(F0,-1)):
   e=(min(a,b),max(a,b));edges[e]+=1;ori[e]+=1 if a<b else -1
 assert all(q==2 for q in edges.values())and not any(ori.values());volume=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6;assert volume>0
 t=np.array(T);ua=abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,2,0]-t[:,0,0])*(t[:,1,1]-t[:,0,1]))*.5;assert ua.min()>1e-13
 normals={};ni={};uvs={};trip=[]
 for i,tri in enumerate(f):
  for a in tri:normals.setdefault((classes[i],a),np.zeros(3));normals[(classes[i],a)]+=norm[i]
 vn=[]
 for k,nv in normals.items():vn.append(nv/np.linalg.norm(nv));ni[k]=len(vn)
 for tex in T:
  q=[]
  for v0 in tex:
   if v0 not in uvs:uvs[v0]=len(uvs)+1
   q.append(uvs[v0])
  trip.append(q)
 return v,f,vn,uvs,trip,ni,classes,{'vertices':len(v),'triangles':len(f),'closed_edges':len(edges),'volume_m3':float(volume),'bounds_m':[v.min(0).tolist(),v.max(0).tolist()],'min_triangle_m2':float(area.min()),'min_uv_area':float(ua.min()),'grade_foot_vertices':int((abs(v[:,1])<=.000075).sum())}
results=[]
for s in recipes:
 aid=s['asset_id'];d=assets/'04'/aid/'r1-folded-source-draft';prod=d/'production';dest=prod/'meshes';dest.mkdir(parents=True,exist_ok=True);(d/'author').mkdir(exist_ok=True);(d/'proof').mkdir(exist_ok=True)
 results0={};canonical=f'work/map001/assets/04/{aid}/r1-folded-source-draft/production'
 for tier,m in [('Near',12),('Far',12 if s['profile']=='two_returns'else 6)]:
  for role in ['Top','Bottom','Core']:
   n=s['waves']*(8 if tier=='Near'else 4)if role=='Core'else (8 if tier=='Near'else 4);v,f,vn,uvs,trip,ni,classes,stats=mesh(s,role,n,m)
   name=f'{tier}_{role}';q=dest/(name+'.obj');lines=['# Original inert folded paperboard physical layers; Y up, meters. No optical or functional device.','o '+name]+['v %.7f %.7f %.7f'%tuple(x)for x in v]+['vn %.7f %.7f %.7f'%tuple(x)for x in vn]+['vt %.8f %.8f'%x for x in uvs]+['s 1']
   for i,tri in enumerate(f):lines.append('f '+' '.join(f'{k+1}/{j}/{ni[(classes[i],k)]}'for k,j in zip(tri,trip[i])))
   q.write_text('\n'.join(lines)+'\n')
   # Actual source delivery is the serialized 7-decimal source OBJ, not unrounded evaluator floats.
   source_v=np.array([list(map(float,line.split()[1:4]))for line in q.read_text().splitlines()if line.startswith('v ')])
   source_volume=np.einsum('ij,ij->i',source_v[f[:,0]],np.cross(source_v[f[:,1]],source_v[f[:,2]])).sum()/6
   stats['serialized_OBJ_volume_m3']=float(source_volume);stats['max_authored_to_serialized_vertex_error_m']=float(np.linalg.norm(source_v-v,axis=1).max())
   assert stats['max_authored_to_serialized_vertex_error_m']<.0000001
   stats['path']=canonical+'/meshes/'+q.name;stats['sha256']=hashlib.sha256(q.read_bytes()).hexdigest();stats['bytes']=q.stat().st_size;results0[name]=stats
 ls=['[gd_scene load_steps=9 format=3]','',f'[ext_resource type="Material" path="{os.path.relpath(stock+"/Inner.tres",canonical)}" id="liner"]',f'[ext_resource type="Material" path="{os.path.relpath(stock+"/Core.tres",canonical)}" id="core"]']
 for n in results0:ls.append(f'[ext_resource type="ArrayMesh" path="meshes/{n}.obj" id="{n}"]')
 ls+=['',f'[node name="{s["name"].replace(" ","_")}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/baseline_candidate_only = true','metadata/integrated = false','metadata/scene_material_import = "BLOCKED_EXACT_SOURCE_IMAGE_LOCAL_MATERIALIZATION"','metadata/use = "Passive original nonblocking detached cardboard scrap; physical paper liner and corrugated core layers. No gameplay."']
 for n in results0:
  tier,role=n.split('_');ls+=['',f'[node name="{n}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{n}")','material_override = ExtResource("'+('core'if role=='Core'else 'liner')+'")',f'visibility_range_begin = {0. if tier=="Near"else 2.3}',f'visibility_range_end = {2.3 if tier=="Near"else 12.}']
 scene=prod/(aid+'.tscn');scene.write_text('\n'.join(ls)+'\n')
 # Exact central flat grade probes: true wave crests, valleys and nominal original liner contacts on actual native indexed cross sections.
 probes=[]
 for k in range(1,s['waves']-1):
  for typ,u in [('crest',k/s['waves']),('valley',(k+.5)/s['waves'])]:
   q,_=coord(s,u,.5,0.);probes.append({'type':typ,'probe_xz_m':q[[0,2]].tolist()})
 result={'recipe':s,'asset_id':aid,'actual_meshed_source':results0,'canonical_scene':canonical+'/'+scene.name,'actual_scene_sha256':hashlib.sha256(scene.read_bytes()).hexdigest(),'source_probe_points':probes,'grade_pivot_m':[1.42,.1,-1.27],'role_source_material_paths':{'Top':stock+'/Inner.tres','Bottom':stock+'/Inner.tres','Core':stock+'/Core.tres'},'full_native_scene_material_gate':'BLOCKED_EXACT_SOURCE_IMAGE_LOCAL_MATERIALIZATION','no_new_donor_texture':True};(d/'author/layout.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print(aid,sum(q['triangles']for q in results0.values()),sum(q['bytes']for q in results0.values()),flush=True)
(P/'proof/authored-folded-board-source.json').write_text(json.dumps({'scope':'Direct actual geometric source only. Production scenes reference exact original real materials. Full native scene and material gate blocked, not verified editable/native drafts nor completed assets.','assets':results},indent=2)+'\n')
