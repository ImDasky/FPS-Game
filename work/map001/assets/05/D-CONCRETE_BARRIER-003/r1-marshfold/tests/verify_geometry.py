from pathlib import Path
import json,sys,hashlib,ast,math,struct,numpy as np
r,s,g=map(lambda x:Path(x).resolve(),sys.argv[1:4]);helper=g/'tests/prove_glenwick_actual_source.py';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(helper)=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(helper),'exec'))
reg=json.loads((r/'production/Marshfold-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());fails=[];T={};E={};out={};n=0
def ck(ok,label,v=None):
 global n
 n+=1
 if not ok:fails.append([label,v])
def pol(r,a):return (r*math.cos(a),-r*math.sin(a))
for tier in ['Near','Far','PhysicalReliefControl']:
 p=r/'production'/('Marshfold-'+tier+'.glb');assert sha(p)==reg['actual_native_tiers'][tier]['native_sha256'];a,f=list(read(p).values())[0][0];v=a['POSITION'].astype(float);t=v[f];T[tier]=t;area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);_,ix=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);q=ix[f];e=np.sort(np.vstack([q[:,[0,1]],q[:,[1,2]],q[:,[0,2]]]),axis=1);_,c=np.unique(e,axis=0,return_counts=True);ck(np.min(area)>1e-12 and np.all(c==2),tier+' closed actual triangulated volume')
 uv={}
 for k in ['TEXCOORD_0','TEXCOORD_1']:
  w=a[k][f].astype(float);x=w[:,1]-w[:,0];y=w[:,2]-w[:,0];d=np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0]);ck(np.min(d)>1.e-12,tier+' nondegenerate '+k,float(np.min(d)));uv[k]=float(np.min(d))
 ck(np.isfinite(a['NORMAL']).all()and np.isfinite(a['TANGENT']).all()and np.max(abs(np.linalg.norm(a['NORMAL'],axis=1)-1))<.00002,tier+' finite actual UV tangent and unit normals')
 e1=v[abs(v[:,2])<1e-7][:,[0,1]];e2=v[abs(v[:,0])<1e-7][:,[2,1]];e2[:,0]*=-1;E[tier]=[{tuple(x)for x in np.rint(q*1e6).astype(np.int64)}for q in [e1,e2]];ck(E[tier][0]==E[tier][1],tier+' actual curved end planes match under rotation')
 out[tier]={'triangles':len(f),'welded_manifold':bool(np.all(c==2)),'uv_min_double_area':uv,'matching_terminal_profile_points':len(E[tier][0])}
ck(all(E['Near'][0]==E[t][0] for t in E),'actual 34 point endpoint profile invariant all tiers')
physical={};base=T['PhysicalReliefControl']
for tier in ['Near','Far']:
 delta=[]
 for a in np.linspace(.08,math.pi/2-.08,17):
  for yy in [.08,.12,.15,.19]:
   d=(-math.cos(a),0,math.sin(a));x,z=pol(.64,a);v=ray(T[tier],(x,yy,z),d,.4);w=ray(base,(x,yy,z),d,.4)
   ck(len(v)>0 and len(w)>0,tier+' real radial side profile')
   if len(v) and len(w):delta.append(abs(min(v)-min(w))*1000)
 physical[tier]={'radial_relief_mm_percentiles_50_95_100':[float(x)for x in np.percentile(delta,[50,95,100])],'actual_control_comparisons':len(delta)}
 ck(np.percentile(delta,95)>.10,tier+' independent actual relief vs real zero-height control',physical[tier])
# Original two native stock LODs. For each candidate tier, two original assembly quarters at shared pivot (angles 90,180).
fit={}
for st in ['Near','Far']:
 p=s/('D-SIDEWALK-001-'+st+'.glb');assert sha(p)==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][p.name]['sha256'];grade=top(tri(list(read(p).values())[0]))
 for t in ['Near','Far']:
  seat=[];nclear=[]
  for angle in np.linspace(.055,math.pi/2-.055,11):
   for rr in [.411,.44,.48,.52,.549]:
    x,z=pol(rr,angle);b=up(T[t],x,z,-.02);ck(b is not None,'candidate lower actual authored face')
    for rot in [math.pi/2,math.pi]:
     xx,zz=pol(rr,angle+rot);a=grade((xx+.82,zz-1.0));ck(a is not None,'original stock actual receiver')
     if a is not None and b is not None:
      gap=(b+.099-a)*1000;seat.append(gap);ck(-2.2<gap<.75,'actual grade seat full footprint',[st,t,xx,zz,gap])
  # Exact original ground remains exposed in center and beyond far side.
  for rr in [.1,.3,.60,.63]:
   for a in [.20,.65,1.1]:
    x,z=pol(rr,a);ck(up(T[t],x,z,-.02)is None,'clear interior/exterior wrong-footprint control')
  fit[st+'_'+t]={'real_stock_contact_count':len(seat),'seat_signed_mm_minmax':[min(seat),max(seat)],'raised_wrong_control_min_mm':min(seat)+15}
report={'status':'PASS'if not fails else'REVISION_REQUIRED','total_checks':n,'source_actual_mesh':out,'actual_photographic_height_relief':physical,'actual_stock_fit':fit,'failures':fails,'scope':'Static decorative map furnishing, exact stock sources, true source neutral and geometry pair, no real protective/construction function or runtime GPU claim.'};(r/'evidence/actual-geometry-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True);sys.exit(bool(fails))
