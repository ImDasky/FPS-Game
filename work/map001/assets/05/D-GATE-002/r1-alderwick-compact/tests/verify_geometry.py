"""Actual independent native export geometry source topology, original sidewalk seat and open scenic aperture. Not a real gate/security or protection design."""
import json,hashlib,sys,ast,math,struct,numpy as np
from pathlib import Path
r,s,g=map(lambda p:Path(p).resolve(),sys.argv[1:4]);helper=g/'tests/prove_glenwick_actual_source.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(helper),'exec'))
reg=json.loads((r/'production/Alderwick-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();fails=[]
def ck(ok,label,x=None):
 if not ok:fails.append([label,x])
def depth(t,x,y):
 a=ray(t,(x,y,.30),(0,0,-1),.6);return None if len(a)==0 else .30-min(a)
R={};res={};loc=reg['native_reference_receiver_position']
for tier in ['Near','Far']:
 p=r/'production'/('Alderwick-'+tier+'.glb');assert sha(p)==reg['native_tiers'][tier]['sha256'];m=shapes(p);assert set(m)=={'StoneSeat','FrameMetal','CivicOrnament'};t={k:tri(v)for k,v in m.items()};R[tier]=t;allp=np.concatenate(list(t.values()));quality={}
 for name,parts in m.items():
  a,f=parts[0];v=a['POSITION'].astype(float);tt=v[f];qr=np.linalg.norm(np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0]),axis=1);_,iv=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);F=iv[f];e=np.sort(np.vstack((F[:,[0,1]],F[:,[0,2]],F[:,[1,2]])),axis=1);_,n=np.unique(e,axis=0,return_counts=True);ck(np.all(n==2)and np.min(qr)>1e-12,tier+' closed positive actual source '+name,[int(sum(n!=2)),float(min(qr))])
  uv={}
  for k in ['TEXCOORD_0','TEXCOORD_1']:
   w=a[k][f].astype(float);b=w[:,1]-w[:,0];c=w[:,2]-w[:,0];d=abs(b[:,0]*c[:,1]-b[:,1]*c[:,0]);uv[k]=[int(sum(d<1.e-12)),float(min(d))];ck(np.min(d)>1e-12,tier+' actual nondegenerate '+k+' '+name,uv[k])
  ck(np.isfinite(a['NORMAL']).all()and np.isfinite(a['TANGENT']).all()and abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.00002,tier+' actual source finite normals '+name);quality[name]={'triangles':len(f),'closed_welded_edges':bool(np.all(n==2)),'actual_UV':uv}
 opening=[];arch=[];post=[];crest=[]
 for x in np.linspace(-.44,.44,15):
  for y in np.linspace(.14,1.80,11):
   v=depth(allp,float(x),float(y));ck(v is None,'actual completely unobstructed open game portal '+tier,[x,y,v]);opening.append([float(x),float(y)])
 for angle in np.linspace(.09,math.pi-.09,25):
  x=.65*math.cos(angle);y=2.07+.445*math.sin(angle);a=depth(t['FrameMetal'],x,y);ck(a is not None and a>.023,'actual continuous formed crown surface '+tier,[x,y,a]);arch.append([x,y,a])
 for sign in [-1,1]:
  x=sign*.65
  for a in [-.025,-.013,.013,.025]:
   for z in [-.021,0.,.021]:
    v=up(t['FrameMetal'],x+a,z,.320);ss=down(t['StoneSeat'],x+a,z,.38);ck(v is not None and ss is not None and abs(v-.333)<.00005 and abs(v-ss)<.00005,tier+' actual metal-to-stone visual seat',[x+a,z,v,ss]);post.append(abs(v-ss))
  for zz in [2.062,2.073,2.083]:
   a=depth(t['FrameMetal'],x,zz);ck(a is not None and a>.020,'actual post/crown closed visual contact '+tier,[x,zz,a]);crest.append(a)
 fits={}
 for stocktier in ['Near','Far']:
  p=s/('D-SIDEWALK-001-'+stocktier+'.glb');assert sha(p)==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][p.name]['sha256'];terrain=top(tri(list(read(p).values())[0]));samples=[]
  for sign in [-1,1]:
   for dx in np.linspace(-.105,.105,7):
    for zz in np.linspace(-.101,.101,7):
     x=sign*.65+dx;v=up(t['StoneSeat'],float(x),float(zz),-.02);grade=terrain((float(x)+loc[0],float(zz)+loc[2]));ck(v is not None and grade is not None,'actual original stone-to-stock surfaces');gap=(v+loc[1]-grade)*1000;ck(-2.5<gap<.70,tier+'/'+stocktier+' genuine seat',[x,zz,gap]);samples.append(gap)
  fits[stocktier]={'actual_contact_samples':len(samples),'signed_seat_minmax_mm':[min(samples),max(samples)],'actual_deliberate_plus_15mm_control_min_clearance_mm':min(samples)+15}
 res[tier]={'actual_mesh_roles':quality,'actual_passage_clear_rays':len(opening),'actual_continuous_arch_surface_rays':len(arch),'actual_post_stone_seating_pairs':len(post),'max_actual_post_stone_seat_gap_mm':max(post)*1000,'actual_post_arch_contact_probes':len(crest),'actual_stock_pairs':fits}
cmp=[]
for angle in np.linspace(.14,math.pi-.14,25):
 x=.65*math.cos(angle);y=2.07+.445*math.sin(angle);a=depth(R['Near']['FrameMetal'],x,y);b=depth(R['Far']['FrameMetal'],x,y);d=abs(a-b)*1000;cmp.append(d);ck(d<3.5,'actual LOD curve envelope match',d)
q={'status':'PASS'if not fails else'REVISION_REQUIRED','actual_tiers':res,'cross_lod_actual_curve_crown_points':len(cmp),'cross_lod_actual_max_difference_mm':max(cmp),'failures':fails,'scope':'Actual closed original open scenic portal, no doors/no locks; original stock seating and traversable passage, game art only. No real-world security engineering or rendering-performance certification.'};(r/'evidence/actual-geometry-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'],[(k,v['actual_stock_pairs'])for k,v in res.items()],max(cmp),fails[:6],flush=True);sys.exit(bool(fails))
