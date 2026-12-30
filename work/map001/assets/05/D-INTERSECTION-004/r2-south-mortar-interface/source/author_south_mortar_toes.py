"""R2 additive physical mortar pointing only, derived from verified stock front intervals and R1 exact registered South curve. Does not alter any R1 mesh, receiver, collision or material."""
from pathlib import Path
import sys,json,hashlib,struct,math
import numpy as np
r1,foundation,r2=map(Path,sys.argv[1:4]);sys.path.insert(0,str(r1/'source'));from redmarsh_layout import SOUTH
sys.path.insert(0,str(r1.resolve().parents[2]/'D-ROAD_CURVE-003/r1/source'))
# Canonical helper may be available beside sibling asset hierarchy; numerical read below is self-contained.
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
reg=json.loads((r1/'production/Redmarsh-physical-register.json').read_text());stock={};original={}
def read(p):
 b=p.read_bytes();sz=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sz]);raw=b[sz+28:]
 def ac(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count']*d,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
 return [(ac(q['attributes']['POSITION']).astype(float),ac(q['indices']).reshape(-1,3).astype(int))for q in j['meshes'][0]['primitives']]
for t in ['Near','Far']:
 p=foundation/('D-CURB-001-'+t+'.glb');assert sha(p)==reg['existing_true_stock_source_glb_sha'][p.name];parts=read(p);v,f=parts[0];tri=v[f];m=(abs(tri[:,:,0]).max(1)<1e-7)&(tri[:,:,1].min(1)<-.14)&(tri[:,:,1].max(1)>.05);a=sorted(zip(tri[m,:,2].min(1),tri[m,:,2].max(1)));occupied=[]
 for lo,hi in a:
  if not occupied or lo>occupied[-1][1]+1e-7:occupied.append([float(lo),float(hi)])
  else:occupied[-1][1]=max(occupied[-1][1],float(hi))
 assert len(occupied)==4
 v,f=parts[1];tri=v[f];m=(abs(tri[:,:,0]-.007).max(1)<1e-7)&(tri[:,:,1].min(1)<.001)&(tri[:,:,1].max(1)>.05);assert sum(m)==10
 stock[t]={'exact_original_curb_sha256':sha(p),'front_stone_occupied_intervals_source_z':occupied,'actual_recessed_original_mortar_face_triangles':int(sum(m)),'actual_recessed_front_q_m':float(np.median(tri[m,:,0])),'actual_recessed_front_y_range_m':[float(tri[m,:,1].min()),float(tri[m,:,1].max())]}
 p=r1/'production'/('RedmarshOblique-'+t+'.glb');assert sha(p)==reg['tiers'][t]['native']['actual_source_sha256'];original[t]={'actual_native_glb_sha256':sha(p),'bytes':p.stat().st_size}
assert stock['Near']['front_stone_occupied_intervals_source_z']==stock['Far']['front_stone_occupied_intervals_source_z']
# Derive longitudinal gaps from the actual source occupied q0 stone surfaces. Preserve original external terminals exactly.
occ=stock['Near']['front_stone_occupied_intervals_source_z'];occupied=sorted([(-q[1]+4*k,-q[0]+4*k) for k in range(2)for q in occ]);scale=SOUTH.total/8.;gaps=[(float(a[1])*scale,float(b[0])*scale) for a,b in zip(occupied,occupied[1:])];assert len(gaps)==7 and all(.005<hi-lo<.006 for lo,hi in gaps)
# Closed formed toe: vertical flush face to 50.6 mm, 7.3mm beveled upper return joins original 7mm set-back, min underside -1.5mm. Original recessed top and all original source surfaces remain exactly unchanged. Existing hidden mortar is overlapped by 0.3mm, not coplanar.
section=[(0.,-.0015),(0.,.0506),(.0073,.0579),(.0073,-.0015)]
verts=[];faces=[];pieces=[]
for i,(lo,hi) in enumerate(gaps):
 p=np.array([SOUTH.pose(q,y,s) for s in [lo,hi] for q,y in section]);center=p.mean(axis=0);quads=[(0,1,2,3),(4,7,6,5)]+[(j,(j+1)%4,(j+1)%4+4,j+4)for j in range(4)];first=len(faces)
 for face_nr,face in enumerate(quads):
  v=p[list(face)];normal=np.cross(v[1]-v[0],v[2]-v[0]);
  if normal@(v.mean(axis=0)-center)<0:v=v[[0,3,2,1]];normal=np.cross(v[1]-v[0],v[2]-v[0])
  normal/=np.linalg.norm(normal);t=(v[1]-v[0]);t/=np.linalg.norm(t);b=np.cross(normal,t);uv=np.column_stack(((v-v[0])@t,(v-v[0])@b))/1.4
  # Unique local metric chart per actual face with generous independent gaps, both UVs nondegenerate.
  chart=(i*6+face_nr);uv0=uv-uv.min(axis=0);uv2=uv0*1.8+np.array([(chart%7)/7.+.009,(chart//7)/6.+.009]);assert uv2.max()<1. and max(np.ptp(uv2,axis=0))<.13
  begin=len(verts);verts.extend(np.column_stack((v,np.tile(normal,(4,1)),uv,np.tile(np.r_[t,1.],(4,1)),uv2)));faces.extend([(begin,begin+1,begin+2),(begin,begin+2,begin+3)])
 pieces.append({'joint_index':i+1,'actual_stock_stone_gap_s_m':[lo,hi],'actual_stock_gap_width_m':hi-lo,'true_wedge_front_q_m':0.,'actual_closed_profile_q_y_m':section,'actual_triangles':len(faces)-first,'native_body_stations_s_m':[lo,hi],'physical_center_m':p.mean(axis=0).tolist()})
v=np.array(verts);f=np.array(faces);assert len(f)==84
# Actual mesh glTF one shared low-complexity body for both existing LODs; one surface/material, unique closed pieces, same unchanged collision proxy covers toe.
B=bytearray();j={'asset':{'version':'2.0','generator':'D-INTERSECTION-004 Redmarsh R2 Local South Stock Mortar Toes'},'buffers':[{}],'bufferViews':[],'accessors':[],'nodes':[{'name':'SouthMortarToe','mesh':0}],'meshes':[],'materials':[{'name':'CurbJoint'}],'scenes':[{'nodes':[0]}],'scene':0}
def acc(a,ctype,typ,target,position=False):
 a=np.ascontiguousarray(a);off=len(B);B.extend(a.tobytes());B.extend(b'\0'*((-len(B))%4));bi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':a.nbytes,'target':target});o={'bufferView':bi,'componentType':ctype,'count':a.shape[0],'type':typ}
 if position:o.update(min=a.min(0).tolist(),max=a.max(0).tolist())
 ix=len(j['accessors']);j['accessors'].append(o);return ix
a={key:acc(v[:,sl].astype('<f4'),5126,typ,34962,key=='POSITION')for key,sl,typ in [('POSITION',slice(0,3),'VEC3'),('NORMAL',slice(3,6),'VEC3'),('TEXCOORD_0',slice(6,8),'VEC2'),('TANGENT',slice(8,12),'VEC4'),('TEXCOORD_1',slice(12,14),'VEC2')]};j['meshes']=[{'name':'Actual seven stock-joint mortar toe bodies','primitives':[{'attributes':a,'indices':acc(f.reshape(-1,1).astype('<u2'),5123,'SCALAR',34963),'material':0,'mode':4}]}];j['buffers'][0]['byteLength']=len(B);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);out=r2/'production/RedmarshR2-SouthMortarToes.glb';out.write_bytes(struct.pack('<III',0x46546c67,2,28+len(js)+len(B))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(B),b'BIN\0')+B)
report={'asset_id':'D-INTERSECTION-004','revision':'R2 localized South mortar toes only','original_r1_exact_native_meshes':original,'original_r1_unchanged_native_collision_sha256':sha(r1/'production/PF_URB_Redmarsh_ObliqueT.tscn'),'original_r1_unchanged_native_receiver_sha256':sha(r1/'production/PF_Map001_Redmarsh_Actual_Stock_Fixture.tscn'),'actual_stock_donor_joint_profiles':stock,'actual_original_stone_gap_source_stations_m':occupied,'exact_original_external_terminals_untouched':True,'actual_source_intervals_scale':scale,'native_overlay_mesh':{'actual_source_sha256':sha(out),'bytes':out.stat().st_size,'triangles':len(f),'actual_closed_piece_count':len(pieces),'single_shared_shape_both_existing_LODs':True},'actual_formed_mortar_joint_toe_pieces':pieces,'scope':'Only seven positive closed low mortar toes in the actual internal South joint intervals; unchanged upper mortar recess and original R1 native scene and collision. No road displacement or source donor repack.'}
(r2/'production/RedmarshR2-mortar-interface-register.json').write_text(json.dumps(report,indent=2)+'\n');print(out,report['native_overlay_mesh'])
