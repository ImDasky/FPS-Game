"""Exact original paired asset/source receivers across actual mixed tiers and
actual decoded placed bin source near/far. No original source edit."""
from pathlib import Path
import json,hashlib,ast,struct,math,sys,itertools,numpy as np
r,q,data=map(lambda p:Path(p).resolve(),sys.argv[1:]);g=r/'source/D-GRATE-003/r1-glenwick/tests/prove_glenwick_actual_source.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(g)=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4'
tree=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['read','tri','ray','top','up','down']],type_ignores=[]),str(g),'exec'))
pin=json.loads((r/'assemblies/civic-street-mixed-001/production/existing-source-pins.json').read_text())['existing_input_pins']
def mesh(n):
 p=r/pin[n]['relative_source'];assert sha(p)==pin[n]['sha256'];return np.concatenate([tri(v)for v in read(p).values()])
def trans(t,x=0,y=0,z=0,rot=0):
 c,s=np.cos(rot),np.sin(rot);q=t.copy();q[:,:,0]=c*t[:,:,0]+s*t[:,:,2]+x;q[:,:,2]=-s*t[:,:,0]+c*t[:,:,2]+z;q[:,:,1]+=y;return q
ts={}
for t in ['Near','Far']:
 w=mesh('D-SIDEWALK-001-'+t+'.glb');m=mesh('marshfold/Marshfold-'+t+'.glb')
 ts[t]={'walk_north':trans(w,z=4),'walk_center':w,'arc0':trans(m,.82,.099,1.,math.pi/2),'arc1':trans(m,.82,.099,1.,math.pi)}
topr={t:{n:top(v)for n,v in b.items()}for t,b in ts.items()};fails=[];rows=[];checks=0
def ck(b,m):
 global checks;checks+=1
 if not b:fails.append(m)
for a,b in itertools.product(['Near','Far'],repeat=2):
 pair=[];gaps=[];neg=[]
 for rho in np.linspace(.410,.550,29):
  x=.82-rho;h1=topr[a]['arc0']((x,1.-.0002));h2=topr[b]['arc1']((x,1.+.0002));p1=topr[a]['arc0']((x,1.));p2=topr[b]['arc1']((x,1.))
  ok=all(v is not None for v in [h1,h2,p1,p2]);ck(ok,['pair_actual_true_port',a,b,float(rho),h1,h2,p1,p2])
  if ok:delta=abs(h1-h2)*1000;pair.append(delta);ck(delta<2.,['same_original_pair_profile',a,b,float(rho),delta])
 for k,rot in [('arc0',math.pi/2),('arc1',math.pi)]:
  t=ts[a][k];raise_body=trans(t,y=.015)
  for ang in np.linspace(.06,math.pi/2-.06,11):
   for rho in [.412,.445,.48,.52,.548]:
    x=.82+rho*np.cos(ang+rot);z=1.-rho*np.sin(ang+rot)
    bottom=up(t,x,z,-.03);ground=topr[b]['walk_north']((x,z));bad=up(raise_body,x,z,-.03)
    ok=bottom is not None and ground is not None and bad is not None;ck(ok,['actual_new_walk_north_base_and_negative',k,a,b,float(x),float(z)])
    if ok:
     gap=(bottom-ground)*1000;negative=(bad-ground)*1000;gaps.append(gap);neg.append(negative);ck(-2.2<gap<.75,['actual_paired_new_grade_seat_with_original_frozen_tolerance',k,a,b,gap]);ck(negative>10.,['actual_raise_15mm_wrong_receiving',k,a,b,negative])
 rows.append({'pair_art_receiver_tiers':[a,b],'actual_port_points':len(pair),'actual_port_max_profile_delta_mm':max(pair)if pair else None,'actual_grade_seats':len(gaps),'actual_grade_mm_minmax':[min(gaps),max(gaps)]if gaps else None,'actual_raised_source_wrong_min_gap_mm':min(neg)if neg else None})
j=json.loads((data/'native-geometry-manifest.json').read_text());binchecks=[]
for tier in ['Near','Far']:
 vv=[]
 for o in j['objects']:
  if not o['path'].startswith('ExistingFrontage/Context/Bin/'+tier):continue
  for m,k in o['parts']:
   v=np.fromfile(data/(m+'.xyz'),'<f4').reshape(-1,3).astype(float);basis=np.array(o['world'][:3]).T;vv.append(v@basis.T+o['world'][3])
 assert vv,tier
 v=np.concatenate(vv);bottom=v[:,1].min();c=np.unique(v[v[:,1]<bottom+.0004],axis=0);pts=[]
 for i in [0,2]:
  for f in [np.argmin,np.argmax]:pts.append(c[f(c[:,i])])
 for rec in ['Near','Far']:
  samples=[]
  for p in pts:
   gr=topr[rec]['walk_center']((p[0],p[2]));ok=gr is not None;ck(ok,['actual_bin_new_source_supported',tier,rec])
   if ok:
    gap=(p[1]-gr)*1000;bad=(p[1]+.025-gr)*1000;ck(abs(gap)<=2.5,['actual_bin_moved_source_seat',tier,rec,gap]);ck(bad>22.5,['source_bin_virtual_raised_negative',tier,rec,bad]);samples.append({'actual_visible_source_bottom_xyz':p.tolist(),'actual_gap_mm':gap,'virtual_raised25mm_gap_mm':bad})
  binchecks.append({'bin_actual_decoded_source_tier':tier,'actual_original_walk_tier':rec,'actual_source_seat_samples':samples})
out={'scope':'Separate replacement of three actual detached instance positions only. Exact original source pair geometry and receiver generated from actual prior GLBs (all mixed tiers); native decoded bin Near/Far actual new pose and exact original receiving stock. Original shared source art/mesh/geometry unchanged. Actual virtual raised source negative controls, no structural approval.','checks':checks,'failures':fails,'actual_original_paired_marshfold_join_and_seat':rows,'actual_bin_mixed_tier_source_seat':binchecks,'status':'PASS'if not fails else'HOLD'}
(q/'evidence/actual-placement-source-seats.json').write_text(json.dumps(out,indent=2,default=lambda x:x.item())+'\n');print(json.dumps({'status':out['status'],'checks':checks,'failures':fails[:8],'arc_pairs':rows,'bin_pairs':len(binchecks)},indent=2));sys.exit(int(bool(fails)))
