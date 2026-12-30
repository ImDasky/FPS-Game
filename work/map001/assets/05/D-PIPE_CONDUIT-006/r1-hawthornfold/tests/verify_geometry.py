"""Decode real GLBs and exact receiver source. Measured decorative appearance and receiver seating only."""
import hashlib,sys,ast,json,math,struct,numpy as np
from pathlib import Path
r,h,g=map(lambda p:Path(p).resolve(),sys.argv[1:4]);reg=json.loads((r/'production/Hawthornfold-physical-register.json').read_text());pins=json.loads((r/'source/receiver-pins.json').read_text());helper=g/'tests/prove_glenwick_actual_source.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(helper),'exec'))
source=[]
for pin in pins['visual_receiver']['mesh_bodies']:
 f=h/'assets/map001/architecture/A-WALL-008'/pin['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==pin['sha256'];vv=[];tt=[]
 for s in f.read_text().splitlines():
  if s.startswith('v '):vv.append(list(map(float,s.split()[1:])))
  if s.startswith('f '):t=[int(z.split('/')[0])-1 for z in s.split()[1:]];assert len(t)==3;tt.append(t)
 source.append(np.array(vv)[tt])
wall=np.concatenate(source);loc=np.array(reg['receiver_native_position'])
def topz(t,x,y):
 a=ray(t,(x,y,.7),(0,0,-1),1.);return None if len(a)==0 else .7-min(a)
def back(t,x,y):
 a=ray(t,(x,y,-.03),(0,0,1),.3);return None if len(a)==0 else -.03+min(a)
def pf(t,x,y):
 a=ray(t,(x,y,.25),(0,0,-1),.30);return None if len(a)==0 else .25-min(a)
def ck(test,label,val=None):
 if not test:failure.append([label,val])
failure=[];results={};R={}
for tier in ['Near','Far']:
 p=r/'production'/('Hawthornfold-'+tier+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['actual_tiers'][tier]['sha256'];m=shapes(p);assert set(m)=={'DecorativeCurve','FormedJointAndEndEdges','MountingClipAndPads'};t={k:tri(a)for k,a in m.items()};R[tier]=t;quality={}
 for role,parts in m.items():
  a,f=parts[0];v=a['POSITION'].astype(float);P=v[f];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);_,i=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);F=i[f];e=np.sort(np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[0,2]])),axis=1);_,n=np.unique(e,axis=0,return_counts=True);uv={}
  ck(np.min(ar)>1e-12 and np.all(n==2),tier+' closed nondegenerate mesh '+role,[float(min(ar)),int(sum(n!=2))]);ck(np.isfinite(a['NORMAL']).all()and np.isfinite(a['TANGENT']).all()and abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.00002,tier+' unit finite normal '+role)
  for k in ['TEXCOORD_0','TEXCOORD_1']:
   w=a[k][f].astype(float);d=w[:,1]-w[:,0];e=w[:,2]-w[:,0];areas=abs(d[:,0]*e[:,1]-d[:,1]*e[:,0]);uv[k]=[float(min(areas)),int(sum(areas<1e-12))];ck(np.min(areas)>1e-12,tier+' valid '+k+' '+role,uv[k])
  quality[role]={'triangles':len(f),'actual_welded_closed':bool(np.all(n==2)),'degenerate_uv':uv}
 body=t['DecorativeCurve'];trim=t['FormedJointAndEndEdges'];mount=t['MountingClipAndPads'];contact=[];floatgap=[];curves=[];rims=[];seats=[];clear=[];miss=[]
 for x0 in reg['mount_local_x']:
  for dx in [-.014,-.005,.005,.014]:
   for yy in [-.040,-.020,.020,.040]:
    p=(x0+dx,yy);backz=back(mount,*p);h=topz(wall,p[0]+loc[0],p[1]+loc[1]);ck(backz is not None and abs(backz)<.00003 and h is not None and abs(h-loc[2]-backz)<.00025,tier+' actual receiver seat',[p,backz,h]);contact.append(abs(h-loc[2]-backz));floatgap.append(abs(h-loc[2]-backz-.04))
  for yy in [-.018,0.,.018]:
   c=pf(body,x0,yy);d=pf(mount,x0,yy);ck(c is not None and d is not None and d>c+.001,tier+' actual physical folded/band relief',[x0,yy,c,d]);rims.append((d-c)*1000)
 for x in np.linspace(-.57,.16,19):
  c=back(body,float(x),0.);b=pf(body,float(x),0.);ck(c is not None and c>.025 and b is not None and b>.09,tier+' actual setback and nonzero thickness',[x,c,b]);clear.append(c)
 for a in np.linspace(0.,math.pi/2,19):
  x=.245+.165*math.sin(a);y=.165*(1-math.cos(a));v=pf(body,x,y);ck(v is not None and v>.092,tier+' actual rounded through curve footprint',[x,y,v]);curves.append(v)
 for x,y in [(-.80,0),(.57,.26),(.35,.30),(.0,.12),(-.2,-.12)]:
  ck(all(pf(v,x,y)is None for v in t.values()),tier+' actual absent external control',[x,y]);miss.append([x,y])
 for x,y in [(-.634,0.),(.20,0.),(.41,.222)]:
  d=pf(trim,x,y);b=pf(body,x,y);ck(d is not None and b is not None and d-b>.0006,tier+' real decorative collar raised above body',[x,y,d,b]);seats.append((d-b)*1000.)
 results[tier]={'actual_quality':quality,'actual_pad_contacts':len(contact),'maximum_abs_wall_gap_mm':1000*max(contact),'deliberately_floating_40mm_negative_min_mm':1000*min(floatgap),'actual_band_crest_over_body_mm':rims,'actual_straight_clearance_samples':len(clear),'actual_min_separate_wall_clearance_mm':1000*min(clear),'actual_curve_sampling':len(curves),'real_trim_crest_mm_above_body':seats,'outside_negative_locations':miss}
near=R['Near'];far=R['Far'];sil=[]
for a in np.linspace(0,math.pi/2,19):
 x=.245+.165*math.sin(a);y=.165*(1-math.cos(a));n=pf(near['DecorativeCurve'],x,y);f=pf(far['DecorativeCurve'],x,y);e=abs(n-f);sil.append(e);ck(e<.002,'cross-LOD actual elbow crown',e)
j={'scope':'Actual independent emitted GLB bytes and exact original registered Wicklow visual source. Receiver placement and visible contacts only; no pipe function, infrastructure assembly, capacity, gameplay or performance claims.','status':'PASS'if not failure else'REVISION_REQUIRED','tiers':results,'cross_lod_crown_samples':len(sil),'cross_lod_max_difference_mm':1000*max(sil),'failures':failure};(r/'evidence/actual-geometry-fit.json').write_text(json.dumps(j,indent=2)+'\n');print(j['status'],failure[:8],[(k,results[k]['maximum_abs_wall_gap_mm'],results[k]['actual_curve_sampling'])for k in results],flush=True);sys.exit(bool(failure))
