"""Independent exact source byte/geometry proof of the targeted central decorative mortar lip. No fabricated collider or real infrastructure model."""
from pathlib import Path
import sys,json,hashlib,ast,math,struct,numpy as np,base64
r,stock,g=map(lambda p:Path(p).resolve(),sys.argv[1:4]);sha=lambda b:hashlib.sha256(b).hexdigest();h=g/'tests/prove_glenwick_actual_source.py';assert sha(h.read_bytes())=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(h.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(h),'exec'))
reg=json.loads((r/'production/R3-physical-register.json').read_text());dep=json.loads((g/'source/shared-dependency-register.json').read_text());N=0;fails=[];out={};newT={};oldT={}
def ck(ok,label,x=None):
 global N
 N+=1
 if not ok:fails.append([label,x])
for tier in ['Near','Far']:
 p=stock/('D-CURB-001-'+tier+'.glb');q=r/'production'/('D-CURB-001-R3Candidate-'+tier+'.glb');a=p.read_bytes();b=q.read_bytes();j=reg['actual_native'][tier];assert sha(a)==j['original_sha256'] and sha(b)==j['corrected_native_sha256']
 delta=json.loads((r/'source'/('CurbLipR3-'+tier+'.byte-delta.json')).read_text());z=bytearray(a)
 for offset,encoded in delta['runs']:
  v=base64.b64decode(encoded);z[offset:offset+len(v)]=v
 ck(bytes(z)==b,tier+' exact independent binary delta replay')
 sz=struct.unpack_from('<I',a,12)[0];J=json.loads(a[20:20+sz]);hdr=sz+28;ck(a[:hdr]==b[:hdr],tier+' GLB metadata and transform exact');pr=J['meshes'][0]['primitives'][1];allowed=set();ids=np.array(j['isolated_vertex_ids'],int)
 for key in ['POSITION','NORMAL','TANGENT']:
  ak=J['accessors'][pr['attributes'][key]];bk=J['bufferViews'][ak['bufferView']];offset=hdr+bk.get('byteOffset',0)+ak.get('byteOffset',0);stride={'VEC3':12,'VEC4':16}[ak['type']]
  for idx in ids:allowed.update(range(offset+int(idx)*stride,offset+(int(idx)+1)*stride))
 dif=set(i for i,(x,y)in enumerate(zip(a,b))if x!=y);ck(len(dif)==436 and dif<=allowed,tier+' every changed byte inside central joint native position/normal/tangent only',len(dif))
 orig=list(read(p).values())[0];new=list(read(q).values())[0]
 for k in orig[0][0]:ck(np.array_equal(orig[0][0][k],new[0][0][k]),tier+' every original stone attribute exact '+k)
 ck(np.array_equal(orig[0][1],new[0][1]),tier+' original stone topology exact')
 old,fi=orig[1];now,fn=new[1];idx=np.array(j['modified_component_triangle_ids']);rest=np.setdiff1d(np.arange(len(old['POSITION'])),ids)
 ck(np.array_equal(fi,fn),tier+' original mortar index array exact');ck(np.array_equal(old['TEXCOORD_0'],now['TEXCOORD_0']),tier+' original mortar UV0 whole exact')
 for k in old:ck(np.array_equal(old[k][rest],now[k][rest]),tier+' all unrelated original mortar data exact '+k)
 tv=now['POSITION'][fn[idx]].astype(float);areas=np.linalg.norm(np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]),axis=1);ck(min(areas)>1e-10,tier+' every central actual corrected triangle positive area')
 v=now['POSITION'];_,widx=np.unique(np.rint(v*1e6).astype(np.int64),axis=0,return_inverse=True);ff=widx[fn[idx]];E=np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[0,2]]]),axis=1);_,counts=np.unique(E,axis=0,return_counts=True);ck(np.all(counts==2),tier+' central welded actual closed manifold')
 no=now['NORMAL'][ids];ta=now['TANGENT'][ids];ck(np.isfinite(no).all()and np.isfinite(ta).all()and max(abs(np.linalg.norm(no,axis=1)-1))<2e-6 and max(abs((no*ta[:,:3]).sum(axis=1)))<2e-6,tier+' actual corrected unit normals/tangent valid')
 oldT[tier]=tri(orig);newT[tier]=tri(new);o,n=top(oldT[tier]),top(newT[tier]);olderr=[];newerr=[];gain=[];gaps=[];raycounts=[];examples=[]
 # Compare exact original surrounding stone lip, independently ray actual corrected source central width from both tiers. No new collision target invented.
 for x in np.unique(np.concatenate([np.linspace(.0002,.029,33),np.linspace(.030,.1998,29),[.001,.006,.007,.015,.027]])):
  base=o((float(x),-2.005));ck(base is not None,tier+' original actual adjacent stone profile')
  for zz in [-2.0028,-2.0015,-2.0,-1.9985,-1.9972]:
   h0=o((float(x),zz));h1=n((float(x),zz));ck(h0 is not None and h1 is not None,tier+' original and corrected solid visual projected support')
   if h0 is None or h1 is None:continue
   olderr.append((base-h0)*1000);newerr.append((base-h1)*1000);gain.append((h1-h0)*1000)
   ck(.0055<=base-h1<=.0105,tier+' physically recessed corrected mortar follows existing exact stone profile',[float(x),zz,base,h1])
   ck(h1>=h0-.000001,tier+' no undercut regression',float(h1-h0))
   hits=ray(tv,(float(x),.14,zz),(0,-1,0),.4);raycounts.append(len(hits));ck(len(hits)==2,tier+' actual closed center component two intersections',[float(x),zz,hits.tolist()])
 # Exact terminal interface, unrelated original internal joint, and exterior footprint are unchanged.
 untouched=0
 for zz in [0.,-.0002,-.9999,-1.,-1.0002,-1.95,-2.005,-1.995,-3.,-3.0002,-3.9998,-4.]:
  for x in np.linspace(.0002,.1998,31):
   h0=o((float(x),zz));h1=n((float(x),zz));ck(h0 is not None and h1 is not None and h0==h1,tier+' original endpoints and other mortar profile exact',[x,zz,h0,h1]);untouched+=1
 # Actual original source curb body and unchanged existing road/gutter/sidewalk contact at edge and reverse side (adjacent existing stock).
 road=stock/('D-ROAD-001-'+tier+'.glb');walk=stock/('D-SIDEWALK-001-'+tier+'.glb')
 for p1 in [road,walk]:assert sha(p1.read_bytes())==dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'][p1.name]['sha256']
 rt=top(tri(list(read(road).values())[0]));wt=top(tri(list(read(walk).values())[0]))
 for zz in np.linspace(-2.0028,-1.9972,25):
  native_road=rt((7.9998,float(zz)));face=ray(newT[tier],(-.02,native_road,float(zz)),(1,0,0),.25);ck(len(face)>0,tier+' actual unchanged road-edge face at road grade');ck(n((.1998,float(zz)))==o((.1998,float(zz))) and wt((.2002,float(zz)))is not None,tier+' unchanged back-footway interface')
 for x in [.0002,.001,.006,.007,.015,.027,.10,.1998]:
  examples.append({'x':x,'adjacent_stone_visual_mm':o((x,-2.005))*1000,'original_center_mortar_visual_mm':o((x,-2.0))*1000,'corrected_center_mortar_visual_mm':n((x,-2.0))*1000})
 out[tier]={'source_central_samples':len(gain),'original_stock_stone_minus_old_mortar_mm_minmax':[float(min(olderr)),float(max(olderr))],'same_original_stock_stone_minus_corrected_center_mortar_mm_minmax':[float(min(newerr)),float(max(newerr))],'actual_direct_top_gain_mm_minmax':[float(min(gain)),float(max(gain))],'actual_two_hit_closed_component_ray_count':raycounts.count(2),'untouched_other_joint_and_port_samples':untouched,'exact_example_profile':examples}
# Cross-LOD actual geometry profile at target and other interfaces; no unrelated shape or route change.
maxcross=0
for zz in [-2.0028,-2.0001,-2.,-1.9972,0.,-4.,-1.,-3.]:
 n=top(newT['Near']);f=top(newT['Far'])
 for x in np.linspace(.0002,.1998,53):
  a,b=n((float(x),zz)),f((float(x),zz));ck(a is not None and b is not None and abs(a-b)<.00003,'actual mixed LOD direct curb profile',[x,zz,a,b]);maxcross=max(maxcross,abs(a-b)*1000)
report={'scope':'Exact original GLB bodies and targeted alternate central cosmetic profile, existing stone profile is comparison; native collider and controller separately tested unchanged. Other internal/terminal mortar joints deliberately not modified. No real infrastructure design.','status':'PASS'if not fails else'REVISION_REQUIRED','actual_checks':N,'actual_tier_results':out,'cross_lod_max_visual_grade_difference_mm':maxcross,'failures':fails};(r/'evidence/actual-source-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True);sys.exit(bool(fails))
