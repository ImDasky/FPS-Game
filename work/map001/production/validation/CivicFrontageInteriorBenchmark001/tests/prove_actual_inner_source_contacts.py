from pathlib import Path
import json,sys,hashlib,numpy as np
d,q=map(lambda p:Path(p).resolve(),sys.argv[1:3]);j=json.loads((d/'native-geometry-manifest.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Actual native world vertices mapped back to unchanged original room datum:
# world=(2.25-z,.1+y,-4+x), never moving a source body.
def local(w):return w[:,[2,1,0]]*np.array([1,1,-1])+np.array([4,-.1,2.25])
def get(prefix,skip=()):
 tris=[];verts=[]
 for o in j['objects']:
  p=o['path']
  if not p.startswith(prefix+'/')or any(p.startswith(k+'/')for k in skip)or 'EyeAcross'not in o['selected_views']:continue
  for m,h in o['parts']:
   v=np.fromfile(d/(m+'.xyz'),'<f4').reshape(-1,3).astype(float);ix=np.fromfile(d/(m+'.idx'),'<i4').reshape(-1,3)
   basis=np.asarray(o['world'][:3]).T;w=v@basis.T+np.asarray(o['world'][3]);p0=local(w);tris.append(p0[ix]);verts.append(p0)
 assert tris,prefix
 return np.concatenate(tris),np.concatenate(verts)
def ray(t,p,dd,length):
 p=np.array(p,float);d=np.array(dd,float);v=t[:,0];e1=t[:,1]-v;e2=t[:,2]-v;h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h);ok=np.abs(det)>1e-12
 inv=np.zeros_like(det);inv[ok]=1/det[ok];s=p-v;u=inv*np.einsum('ij,ij->i',s,h);a=np.cross(s,e1);b=inv*(a@d);l=inv*np.einsum('ij,ij->i',e2,a)
 ok&=(u>=-1e-7)&(b>=-1e-7)&(u+b<=1.000001)&(l>=-1e-7)&(l<=length)
 return p+d*float(l[ok].min())if np.any(ok)else None
floors=np.concatenate([get('InnerRoom/'+k)[0]for k in ['Rowan04','Rowan02','Rowan24','Rowan22']]);ceil,_=get('InnerRoom/MerrinCeiling')
street,_=get('ExistingFrontage/Street');entry,_=get('ExistingFrontage/Context/WicklowEntry',['ExistingFrontage/Context/WicklowEntry/Seal','ExistingFrontage/Context/WicklowEntry/Lamp'])
total=0;fails=[];grade=[];wall=[];ap=[];side=[];props=[]
def ck(ok,record):
 global total
 total+=1
 if not ok:fails.append(record)
for x in np.linspace(1.46,2.54,27):
 a=ray(street,[x,.25,.492],[0,-1,0],.42);b=ray(entry,[x,.25,.136],[0,-1,0],.42);c=ray(floors,[x,.25,-.222],[0,-1,0],.42);vals=[v[1]*1000 if v is not None else None for v in [a,b,c]]
 ok=all(v is not None for v in vals) and abs(vals[0])<=1.5 and 7<=vals[1]<=20 and abs(vals[2])<=1.5
 d0={'station_local_x':float(x),'actual_true_source_grade_mm':vals,'pass':bool(ok)};grade.append(d0);ck(ok,d0)
for n,zoff,turn in [('InnerRearA',-4,False),('InnerRearB',-4,False),('InnerSideA',0,True),('InnerSideB',-2,True)]:
 rows=[]
 for u in [.2,.7,1.3,1.8]:
  for v in [.04,.10]:
   # Exactly original local wall transforms audited in native scene.
   x,z=(v,zoff-u) if turn else (u+(2 if n=='InnerRearB'else 0),zoff+v)
   lo=ray(floors,[x,.25,z],[0,-1,0],.5);hi=ray(ceil,[x,2.85,z],[0,1,0],.38)
   a=lo[1]*1000 if lo is not None else None;b=(hi[1]-3.)*1000 if hi is not None else None
   f={'partition':n,'local_core':[u,v],'source_floor_delta_mm':a,'source_ceiling_delta_mm':b,'pass':a is not None and b is not None and abs(a)<=1.5 and abs(b)<=2}
   rows.append(f);ck(f['pass'],f)
 wall.append({'partition':n,'contacts':rows})
for r in [.02,.10]:
 for ox,oz in [(r,0),(-r,0),(0,r),(0,-r)]:
  hit=ray(ceil,[2+ox,2.87,-2+oz],[0,1,0],.4);ok=(hit is None) if r<.025 else (hit is not None)
  v={'offset_local':[ox,oz],'actual_mesh_present':hit is not None,'pass':bool(ok)};ap.append(v);ck(ok,v)
s,_=get('InnerRoom/WindowToSideStreet');north,_=get('ExistingFrontage/Context/RidgemereNorth')
for y in [.2,.6,2.8]:
 for z in [-.005,-.01]:
  a=ray(s,[3.75,y,z],[1,0,0],.8);b=ray(north,[4.12,y,-.05],[0,0,1],.4);neg=ray(s+[0,0,-.025],[3.75,y,-.005],[1,0,0],.8)
  ok=a is not None and b is not None and abs(a[0]-4.)<.003 and abs(b[2])<.003 and neg is None
  f={'local_y':y,'local_z':z,'actual_side_return_room_face_x':a[0]if a is not None else None,'actual_north_frontage_back_z':b[2]if b is not None else None,'real_withdrawn_source_negative':neg is None,'pass':bool(ok)}
  side.append(f);ck(ok,f)
for name in ['ElsenOriginalWritingTable','IdraOriginalChair']:
 t,v=get('InnerRoom/'+name);lowest=v[:,1].min();cand=np.unique(v[v[:,1]<=lowest+.0004],axis=0);points=[]
 for i in [0,2]:
  for f in [np.argmin,np.argmax]:points.append(cand[f(cand[:,i])])
 for p in points:
  g=ray(floors,[p[0],.25,p[2]],[0,-1,0],.45);gap=(p[1]-g[1])*1000 if g is not None else None
  ok=gap is not None and abs(gap)<=2.5
  v={'prop':name,'actual_lowest_source_point':p.tolist(),'actual_grade_gap_mm':gap,'virtual_raised25mm_gap_mm':gap+25 if gap is not None else None,'pass':bool(ok)}
  props.append(v);ck(ok,v)
report={'scope':'Actual visible decoded native source mesh triangles selected by EyeAcross, true original room placement. Floor and ceiling source contact distinct from native proxies. Service hole, side return edges with virtual withdrawal, actual furniture bottom contacts, threshold. No omitted original native gate failures or exterior foundation/roof approval.','actual_native_geometry_manifest_sha256':sha(d/'native-geometry-manifest.json'),'predeclared_gate_sha256':sha(q/'source/source-contact-predeclared-gates.json'),'actual_source_checks':total,'actual_source_failures':fails,'actual_source_grade_sections':grade,'actual_source_room_partition_contacts':wall,'actual_source_service_aperture':ap,'actual_source_original_side_return_corner':side,'actual_source_furniture_contacts':props,'status':'PASS'if not fails else'HOLD'}
(q/'evidence/actual-inner-source-contact.json').write_text(json.dumps(report,indent=2,default=lambda x:x.item())+'\n');print('SOURCE',total-len(fails),total,'actual held',len(fails),fails[:10]);sys.exit(int(bool(fails)))
