"""Independent read of the emitted GLB bytes, not the author's Blender state, to check real face relief, pocket/seat contacts, stock preservation and wrong controls."""
import math,struct,json,sys,hashlib,ast
import numpy as np
from pathlib import Path
r,f,g=map(lambda p:Path(p).resolve(),sys.argv[1:4]);helper=g/'tests/prove_glenwick_actual_source.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4'
m=ast.parse(helper.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(helper),'exec'))
reg=json.loads((r/'production/Lindenfold-physical-register.json').read_text());cx,cy=reg['center_x_blender_y'];R={};out={};failed=[]
def ck(test,label,samples=None):
 if not test:failed.append([label,samples])
for tier in ['Near','Far']:
 p=r/'production'/('Lindenfold-'+tier+'.glb');assert hashlib.sha256(p.read_bytes()).hexdigest()==reg['native_tiers'][tier]['native_glb']['sha256'];sh=shapes(p);assert len(sh)==6
 o=f/('D-SIDEWALK-001-'+tier+'.glb');assert hashlib.sha256(o.read_bytes()).hexdigest()==reg['native_tiers'][tier]['original_stock_source_sha256'];stock=tri(list(read(o).values())[0]);t={k:tri(a)for k,a in sh.items()};t['Receiver']=np.concatenate((t['ReceiverCastSlab'],t['ReceiverWalkJoint']));tops={k:top(v)for k,v in t.items()};base=top(stock);q={};R[tier]=(tops,base)
 for role,part in sh.items():
  a,faces=part[0];v=a['POSITION'].astype(float);tr=v[faces];pa=np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1);ck(np.min(pa)>1.e-12,'nondegenerate triangle '+role+' '+tier,float(np.min(pa)))
  _,ids=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);ff=ids[faces];edges=np.sort(np.concatenate((ff[:,[0,1]],ff[:,[1,2]],ff[:,[0,2]])),axis=1);su,mu=np.unique(edges,axis=0,return_counts=True);ck(np.all(mu==2),'closed welded manifold '+role+' '+tier,int(np.sum(mu!=2)))
  uv={}
  for name in ['TEXCOORD_0','TEXCOORD_1']:
   tc=a[name][faces].astype(float);aa=tc[:,1]-tc[:,0];bb=tc[:,2]-tc[:,0];da=abs(aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0]);uv[name]=[int(sum(da<1.e-12)),float(min(da))];ck(np.min(da)>1.e-12,'valid '+name+' '+role+' '+tier,uv[name])
  ck(np.isfinite(a['NORMAL']).all() and abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.00002 and np.isfinite(a['TANGENT']).all(),'unit finite shading '+role+' '+tier)
  q[role]={'tris':len(faces),'welded_edges':len(mu),'nonmanifold':int(sum(mu!=2)),'minimum_double_face_area':float(min(pa)),'uv_minima':uv}
 relief=[];controls=[];flat=[];gaps=[];support=[];s2=[];oldgrades=[]
 for i,l in enumerate(reg['leaf_samples']):
  p=(l['x'],l['z']);h=tops['LeafRelief'](p);d=tops['CoverFace'](p);old=base(p);ck(h is not None and abs(h-l['crest'])<.000025 and abs(d-.094)<.000025 and bool(old) and old>.099,'true folio crest and real original wrong control '+tier+' '+str(i),[h,d,old]);relief.append(None if h is None else (h-d)*1000.);controls.append(old)
 for i,(x,z)in enumerate(reg['flat_face_controls']):
  p=(x,z);d=tops['CoverFace'](p);h=tops['LeafRelief'](p);ck(h is None and d is not None and abs(d-.094)<.00002,'true interleaf floor '+tier+' '+str(i),[h,d]);flat.append(d)
 for side in range(4):
  a=side*math.pi/2;co,si=math.cos(a),math.sin(a)
  for run in np.linspace(-.247,.247,9):
   def point(dx):return(cx+dx*co-run*si,-cy-dx*si-run*co)
   p=point(.308);h=tops['OuterCasting'](p);ck(tops['CoverFace'](p)is None and tops['Receiver'](p)is None and h is not None and abs(h-.074)<.00003,'true surrounding joint drops '+tier,[p,h]);gaps.append(h)
   p=point(.298);toprim=tops['OuterCasting'](p);under=up(t['CoverFace'],*p,lo=.062);ck(toprim is not None and under is not None and abs(toprim-under)<.00002 and abs(under-.074)<.000025,'actual plate on frame '+tier,[p,toprim,under]);s2.append([toprim,under])
   # Wrong float is the exact plate coordinates translated vertically 8mm, should fail physical contact if substituted.
   wrong=up(t['CoverFace']+np.array([0,.008,0]),*p,lo=.062);ck(wrong is not None and abs((wrong-toprim)-.008)<.00003,'8mm raised actual-mesh failed control '+tier)
   p=point(.326);s=tops['SeatCast'](p);bottom=up(t['OuterCasting'],*p,lo=.047);ck(s is not None and bottom is not None and abs(s-.058)<.000025 and abs(s-bottom)<.000025,'actual frame on formed stock seat '+tier,[p,s,bottom]);support.append([s,bottom])
 for x in np.linspace(.215,1.985,25):
  for z in np.linspace(-3.985,-.015,41):
   if abs(x-cx)<.354 and abs(z+cy)<.354:continue
   h,d=base((x,z)),tops['Receiver']((x,z));ck(h is not None and d is not None and abs(h-d)<.000025,'outside stock changed '+tier,[x,z,h,d]);oldgrades.append(abs(h-d) if h is not None and d is not None else 99.)
 out[tier]={'meshes':q,'embossed_crests_checked':len(relief),'crest_relief_mm_min_max':[min(x for x in relief if x),max(x for x in relief if x)],'original_uncut_negative_controls':len(controls),'real_face_floor_controls':len(flat),'recess_ring_probe_count':len(gaps),'recess_ring_depth_below_face_mm':(.094-max(gaps))*1000,'frame_seat_pairs':len(support),'frame_seat_worst_mm':max(abs(a-b)*1000 for a,b in support),'plate_frame_pairs':len(s2),'plate_frame_worst_mm':max(abs(a-b)*1000 for a,b in s2),'float_8mm_wrong_samples':len(s2),'stock_outside_preservation_samples':len(oldgrades),'stock_max_grade_difference_mm':max(oldgrades)*1000}
mix=[]
for a,(tops,_) in R.items():
 for b,(_,original) in R.items():
  for z in [-.001,-3.999]:
   for x in np.linspace(.22,1.98,33):
    d,h=tops['Receiver']((x,z)),original((x,z));mix.append(abs(d-h));ck(abs(d-h)<.0008,'actual mixed original stock seam')
ans={'scope':'Emitted actual Near/Far GLBs independently decoded, dimensions in metres unless noted. Reconstruction uses plan rays through visible triangles, not controller collision. Not real hardware design or load calculations.','result':'PASS'if not failed else 'REVISION_REQUIRED','actual_tiers':out,'mixed_end_profiles':len(mix),'cross_tier_stock_max_difference_mm':1000*max(mix),'failures':failed};(r/'evidence/actual-source-geometry.json').write_text(json.dumps(ans,indent=2)+'\n');print(ans['result'],[(k,v['crest_relief_mm_min_max'],v['stock_outside_preservation_samples'])for k,v in out.items()],len(mix),failed[:10]);sys.exit(int(bool(failed)))
