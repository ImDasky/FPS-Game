"""Direct independent inspection of actual exported geometry, exact original stock receiver and unchanged adjoining terminal planes. Decorative art only."""
from pathlib import Path
import sys,json,hashlib,ast,math,struct,numpy as np
r,stock,g=map(lambda x:Path(x).resolve(),sys.argv[1:4]);helper=g/'tests/prove_glenwick_actual_source.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(helper),'exec'))
reg=json.loads((r/'production/Brackendale-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();fails=[];mesh={};sh={};ends={};checks={}
def ck(ok,label,val=None):
 if not ok:fails.append([label,val])
def side(t,y,z,sign):
 o=(sign*.35,y,z);d=(-sign,0,0);a=ray(t,o,d,.4);return None if len(a)==0 else sign*(.35-min(a))
for name in ['Near','Far','PhysicalReliefControl']:
 p=r/'production'/('Brackendale-'+name+'.glb');assert sha(p)==reg['actual_native_tiers'][name]['native_sha256'];q=list(read(p).values())[0][0];a,f=q;v=a['POSITION'].astype(float);t=v[f];sh[name]=t;area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
 _,ids=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);F=ids[f];e=np.sort(np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[0,2]])),axis=1);_,cnt=np.unique(e,axis=0,return_counts=True);uv={}
 ck(np.min(area)>1e-12 and np.all(cnt==2),name+' closed positive mesh',[float(min(area)),int(sum(cnt!=2))])
 for k in ['TEXCOORD_0','TEXCOORD_1']:
  w=a[k][f].astype(float);aa=w[:,1]-w[:,0];bb=w[:,2]-w[:,0];z=abs(aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0]);uv[k]=[float(min(z)),int(sum(z<1e-12))];ck(np.min(z)>1e-12,name+' nondegenerate '+k,uv[k])
 ck(np.isfinite(a['NORMAL']).all()and np.isfinite(a['TANGENT']).all()and abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.00002,name+' actual unit finite normals')
 ends[name]=[{tuple(z)for z in np.rint(v[abs(v[:,2]-x)<.0000001,:2]*1e6).astype(np.int64)}for x in [0.,-1.]]
 mesh[name]={'source_triangles':len(f),'actual_welded_mesh_manifold':bool(np.all(cnt==2)),'minimum_double_area_m2':float(min(area)),'UVs':uv,'terminal_pair_identical':ends[name][0]==ends[name][1],'actual_terminal_profile_stations':len(ends[name][0])}
 ck(ends[name][0]==ends[name][1],name+' exact matching physical terminal profile')
ck(all(ends['Near'][0]==ends[n][0]for n in ends),'all near/far/control actual terminal profile exact, no grid widening')
# Actual visible side depth and real source-height paired control ray depth. Near/far physically fluted shape and macro crown.
audit={};original=sh['PhysicalReliefControl']
for tier in ['Near','Far']:
 t=sh[tier];reliefs=[];flutes=[];dis=[]
 for sign in [-1,1]:
  for zz in [-.08,-.38,-.65,-.93]:
   for yy in [.14,.19,.24,.29]:
    a=side(t,yy,zz,sign);b=side(original,yy,zz,sign);ck(a is not None and b is not None,tier+' genuine exposed sampled surface');dis.append(abs(a-b)*1000)
  for zz in [-.205,-.5,-.795]:
   for yy in [.16,.22,.28]:
    a=side(t,yy,zz,sign);b=side(t,yy,zz-.143,sign);ck(a is not None and b is not None and abs(b)-abs(a)>.012,tier+' actual molded flute vs surrounding side',[sign,zz,yy,a,b]);flutes.append((abs(b)-abs(a))*1000)
  for yy in np.linspace(.125,.345,11):
   for zz in np.linspace(-.95,-.05,35):
    a=side(t,float(yy),float(zz),sign);b=side(original,float(yy),float(zz),sign)
    if a is not None and b is not None:reliefs.append(abs(a-b)*1000)
 audit[tier]={'actual_fluted_side_depth_mm_minmax':[float(min(flutes)),float(max(flutes))],'actual_flute_stations':len(flutes),'height_relief_ray_comparison_count':len(reliefs),'physical_relief_vs_flat_control_mm_percentiles_50_95_99_max':[float(z)for z in np.percentile(reliefs,[50,95,99,100])]}
 ck(np.percentile(reliefs,95)>.16,tier+' measurable real depth not only normal map',audit[tier])
# Real same rendered original sidewalk surface with 3 independent 1m fixtures, not hand-picked geometry.
fit={};mount=reg['native_placement_first']
for nt in ['Near','Far']:
 p=stock/('D-SIDEWALK-001-'+nt+'.glb');assert sha(p)==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][p.name]['sha256'];s=tri(list(read(p).values())[0]);surface=top(s);pairs=[]
 for mt in ['Near','Far']:
  a=sh[mt];bottoms=[]
  for oz in [0.,-1.,-2.]:
   for x in np.linspace(-.144,.144,7):
    for z in np.linspace(-.94,-.06,13):
     base=up(a,float(x),float(z),-.02);grade=surface((float(x)+mount['x'],float(z)+oz));ck(base is not None and grade is not None,nt+mt+' actual receiver and module bottom')
     gap=(mount['y']+base-grade)*1000.;pairs.append(gap);bottoms.append(gap);ck(-2.2<gap<.75,nt+mt+' correct visible full-base static seat contact',[x,z,oz,gap])
  fit[nt+'_'+mt]={'actual_stock_pose_contacts':len(bottoms),'actual_signed_base_seat_mm_minmax':[min(bottoms),max(bottoms)],'deliberately_lifted_15mm_clearance_min_mm':min(bottoms)+15}
report={'scope':'Independent actual native meshes and original registered sidewalk source triangles; actual solid art, physical height delta and end seam, not real protective engineering or native GPU/performance.','status':'PASS'if not fails else'REVISION_REQUIRED','actual_mesh':mesh,'actual_shape':audit,'actual_receiving_pairs':fit,'matched_terminal_profile_count':len(ends['Near'][0]),'failures':fails};(r/'evidence/actual-geometry-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],audit,fit,fails[:6],flush=True);sys.exit(bool(fails))
