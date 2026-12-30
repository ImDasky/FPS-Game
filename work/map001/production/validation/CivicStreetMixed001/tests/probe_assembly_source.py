"""Direct actual GLB triangles with exact original scene placements. All local tier pairs fully evaluated; whole tier assignments reconciled by those actual interfaces. No real infrastructure engineering."""
from pathlib import Path
import sys,json,hashlib,ast,math,struct,numpy as np,itertools
root,a=map(lambda x:Path(x).resolve(),sys.argv[1:3]);g=root/'source/D-GRATE-003/r1-glenwick/tests/prove_glenwick_actual_source.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(g)=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4'
m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(g),'exec'))
pins=json.loads((a/'production/existing-source-pins.json').read_text())['existing_input_pins'];fails=[];rows={};tests=0;intentional=[];T={}
def ck(ok,msg,val=None):
 global tests
 tests+=1
 if not ok:fails.append({'check':msg,'actual':val})
def source(n):
 p=root/pins[n]['relative_source'];assert sha(p)==pins[n]['sha256'];return read(p)
def trans(t,x=0,y=0,z=0,rot=0):
 c,s=math.cos(rot),math.sin(rot);q=t.copy();q[:,:,0]=c*t[:,:,0]+s*t[:,:,2]+x;q[:,:,2]=-s*t[:,:,0]+c*t[:,:,2]+z;q[:,:,1]+=y;return q
def mesh(n):return np.concatenate([tri(v)for v in source(n).values()])
def world(tier):
 road=mesh('D-ROAD-001-'+tier+'.glb');curb=mesh('D-CURB-001-'+tier+'.glb');walk=mesh('D-SIDEWALK-001-'+tier+'.glb')
 orig=source('wickmarsh/Wickmarsh-'+tier+'.glb');delta=source('wickmarsh-settled/WickmarshRecoveryBasin-'+tier+'.glb')
 # Exact R2 runtime script replaces cast03 and adds its finite real lens. Names may receive suffix in far tier.
 pieces=[tri(v)for k,v in orig.items()if not k.startswith('GutterCast03')];assert len(pieces)==5
 replace=next(v for k,v in delta.items()if k.startswith('SettledCast03'));lens=next(v for k,v in delta.items()if k.startswith('GravityWater'))
 wick=trans(np.concatenate([*pieces,tri(replace),tri(lens)]),z=-4,rot=math.pi)
 gw=trans(mesh('glenwick/Glenwick-'+tier+'.glb'),z=-4)
 m=mesh('marshfold/Marshfold-'+tier+'.glb')
 return {'ROAD_BEFORE':trans(road,x=-8,z=4),'ROAD_AFTER':trans(road,x=-8,z=-4),'WICK':wick,'CURB_BEFORE':trans(curb,z=4),'CURB_CENTER':curb,'CURB_AFTER':trans(curb,z=-4),'WALK_BEFORE':trans(walk,z=4),'WALK_CENTER':walk,'GLENWICK':gw,'MARSH_0':trans(m,.82,.099,-1,math.pi/2),'MARSH_1':trans(m,.82,.099,-1,math.pi),'WICK_WATER_ONLY':trans(tri(lens),z=-4,rot=math.pi)}
tiers=['Near','Far'];T={tier:world(tier)for tier in tiers};TOP={t:{k:top(v)for k,v in y.items()}for t,y in T.items()}
# Direct two-sided probes, include exact plane and 0.2mm each side. Distinguish intended curb height step, mortar recess, wheel gutter profile from missing receiver geometry.
eps=.0002
interfaces=[
 ('ROAD_NORTH','ROAD_BEFORE','WICK','z',0.,np.linspace(-7.98,-.02,81),'longitudinal',.0035),
 ('ROAD_SOUTH','WICK','ROAD_AFTER','z',-4.,np.linspace(-7.98,-.02,81),'longitudinal',.0035),
 ('CURB_NORTH','CURB_BEFORE','CURB_CENTER','z',0.,np.linspace(.003,.197,29),'longitudinal',.008),
 ('CURB_SOUTH','CURB_CENTER','CURB_AFTER','z',-4.,np.linspace(.003,.197,29),'longitudinal',.008),
 ('WALK_NORTH','WALK_BEFORE','WALK_CENTER','z',0.,np.linspace(.202,1.998,61),'longitudinal',.0075),
 ('WALK_SOUTH','WALK_CENTER','GLENWICK','z',-4.,np.linspace(.202,1.998,61),'longitudinal',.0075),
 ('WICK_CURB','WICK','CURB_CENTER','x',0.,np.linspace(-3.98,-.02,101),'intentional_curb_step',.16),
 ('CURB_WALK','CURB_CENTER','WALK_CENTER','x',.2,np.linspace(-3.98,-.02,101),'lateral',.008),
 ('CURB_GL','CURB_AFTER','GLENWICK','x',.2,np.linspace(-7.98,-4.02,101),'lateral',.008)]
for label,k1,k2,axis,v,samples,mode,tol in interfaces:
 rows[label]={}
 for l,h in itertools.product(tiers,repeat=2):
  first,second=TOP[l][k1],TOP[h][k2];errs=[];gaps=[];plateau=[]
  for s in samples:
   a1=(s,v+eps)if axis=='z'else(v-eps,s);a2=(s,v-eps)if axis=='z'else(v+eps,s);mid=(s,v)if axis=='z'else(v,s)
   y1,y2=first(a1),second(a2);f1,f2=first(mid),second(mid)
   ok=all(i is not None for i in [y1,y2,f1,f2]);ck(ok,label+' '+l+'/'+h+' both physical side and exact terminal plane',[float(s),y1,y2,f1,f2])
   if not ok:gaps.append([float(s),y1,y2,f1,f2]);continue
   err=abs(y1-y2);errs.append(err)
   if mode=='intentional_curb_step':
    ck(.025<err<tol,label+' intended raised curb step (not gap)',[float(s),float(err)])
    # actual curb face spans road top along the contact plane; no visible void below road elevation.
    hit=ray(T[h][k2],(-.02,y1,float(s)),(1,0,0),.25);ck(len(hit)>0,label+' direct curb face at adjacent actual raised/settled road grade',[float(s),float(y1)])
   else:ck(err<=tol,label+' actual mixed-tier physical step within source intended seam budget',[float(s),float(err),tol])
  rows[label][l+'_'+h]={'probes':len(samples),'missing_or_noncontact':len(gaps),'step_mm_minmax':[float(min(errs)*1000),float(max(errs)*1000)]if errs else None,'intended_type':mode,'fail_locations':gaps}
# Exact two quarter arc joins at shared x-side center, two true separate assemblies. Rays each side and exact seam, then original receiver bottom/base contact.
rows['MARSH_JOIN']={};rows['MARSH_SEAT']={}
for A,B in itertools.product(tiers,repeat=2):
 q=TOP[A]['MARSH_0'];p=TOP[B]['MARSH_1'];err=[]
 for rho in np.linspace(.410,.550,29):
  x=.82-rho;aa,bb=q((x,-1-eps)),p((x,-1+eps));c,d=q((x,-1)),p((x,-1));ok=all(v is not None for v in [aa,bb,c,d]);ck(ok,'Marshfold actual adjoining arc seam',[A,B,float(rho),aa,bb,c,d])
  if ok:err.append(abs(aa-bb)*1000);ck(abs(aa-bb)<.002,'Marshfold actual joined face top variation',[A,B,aa,bb])
 rows['MARSH_JOIN'][A+'_'+B]={'pairs':29,'actual_profile_step_mm_max':float(max(err))if err else None}
 walk=TOP[B]['WALK_CENTER'];gap=[]
 for k in ['MARSH_0','MARSH_1']:
  art=T[A][k];rot=math.pi/2 if k=='MARSH_0'else math.pi
  for ang in np.linspace(.06,math.pi/2-.06,11):
   for rho in [.412,.445,.48,.52,.548]:
    x=.82+rho*math.cos(ang+rot);z=-1-rho*math.sin(ang+rot);bottom=up(art,x,z,-.03);gr=walk((x,z));ok=bottom is not None and gr is not None;ck(ok,'Marshfold real unchanged stock seat',[A,B,x,z]); 
    if ok:
     delta=(bottom-gr)*1000;gap.append(delta);ck(-2.2<delta<.75,'Marshfold actual stock visual contact',float(delta))
 rows['MARSH_SEAT'][A+'_'+B]={'pairs':len(gap),'signed_gap_mm_minmax':[float(min(gap)),float(max(gap))]if gap else None,'wrong_raised_15mm_min_gap':float(min(gap)+15)if gap else None}
# Real wrong shifted interfaces: translate true adjacent mesh 10mm away, prove gap not merely synthesized from prescribed tolerance.
controls=[]
for label,k1,k2,axis,v,samples,mode,tol in interfaces:
 if axis!='z':continue
 for t in tiers:
  shift=+0.01;bad=top(trans(T[t][k2],z=-shift));s=float(samples[len(samples)//2]);point=(s,v-.005);good=TOP[t][k2](point);neg=bad(point);ck(good is not None and neg is None,label+' real wrong longitudinal offset rejects',[t,good,neg]);controls.append({'id':label,'tier':t,'correct_top':good,'wrong_10mm_shift_top':neg})
# Actual original source body has no second stock sidewalk under Glenwick: direct real slots stay open to previous cavity floor.
r=json.loads((root/'source/D-GRATE-003/r1-glenwick/production/Glenwick-physical-register.json').read_text());grate={}
for t in tiers:
 hit=[];g0=TOP[t]['GLENWICK'];old=top(trans(mesh('D-SIDEWALK-001-'+t+'.glb'),z=-4))
 for q in r['actual_open_slot_samples_and_rib_controls']:
  x,z=q['actual_probe_x'],q['actual_probe_z']-4;v=g0((x,z));u=old((x,z));ok=v is not None and u is not None and abs(v+.025)<.00005 and u>.099;ck(ok,'actual Glenwick open-slot without second stock underneath',[t,x,z,v,u]);hit.append([x,z,v])
 grate[t]={'open_slots':len(hit)}
# Entire assembly pairwise matrix closure covers independent LOD families. Report exact evaluated interactions, not every full render combination.
report={'scope':'Actual existing GLB source triangles transformed by new test scene, no donor duplication. Exact pairwise mixed-tier adjacency; not engine GPU or real infrastructure engineering.','status':'PASS'if not fails else'REVISION_REQUIRED','checks':tests,'actual_interfaces':rows,'wrong_widened_controls':controls,'actual_glenwick_open_control':grate,'matrix_note':'Every applicable two-family Near/Far combination was actually sampled at each listed interface; this is not a claim of enumerating every whole-scene rendering state.','failures':fails}
(a/'evidence/actual-source-interface-report.json').write_text(json.dumps(report,indent=2)+'\n');print('checks',tests,'failures',len(fails),fails[:10],flush=True);print([(k,[(j,v)for j,v in q.items()])for k,q in rows.items()],flush=True);sys.exit(bool(fails))
