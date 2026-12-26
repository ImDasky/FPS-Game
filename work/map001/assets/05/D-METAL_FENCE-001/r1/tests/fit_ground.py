"""Two independent released R4 native GLB visual tiers. Source spheres are not low-poly surrogate receivers. Choose nominal post seat by the lower measured contact, not by the .1m walking proxy."""
from pathlib import Path
import struct,json,hashlib,numpy as np
r=Path(__file__).resolve().parents[1];h=r/'host';E=r/'evidence'
def mesh(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);off=28+n;chunks=[]
 def ac(id_):
  a=j['accessors'][id_];v=j['bufferViews'][a['bufferView']];ty={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];num={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.frombuffer(b,ty,count=a['count']*num,offset=off+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,num)
 for m in j['meshes'][0]['primitives']:chunks.append(ac(m['attributes']['POSITION'])[ac(m['indices']).astype(int).ravel()].reshape(-1,3,3))
 return np.concatenate(chunks).astype('float64')
def elevation(v,x,z):
 z= -((-z)%4);xz=v[:,:,[0,2]];p=xz[:,0,:];a=xz[:,1]-p;b=xz[:,2]-p;t=np.array([x,z])-p;det=a[:,0]*b[:,1]-a[:,1]*b[:,0];ok=np.abs(det)>1e-14;i0=np.flatnonzero(ok);b1=(t[i0,0]*b[i0,1]-t[i0,1]*b[i0,0])/det[i0];b2=(a[i0,0]*t[i0,1]-a[i0,1]*t[i0,0])/det[i0];sel=(b1>=-1e-8)&(b2>=-1e-8)&(b1+b2<=1.00000002);assert sel.any();vv=v[i0[sel]];return max(vv[:,0,1]+b1[sel]*(vv[:,1,1]-vv[:,0,1])+b2[sel]*(vv[:,2,1]-vv[:,0,1]))
meshes={tier:mesh(h/('D-SIDEWALK-001-'+tier+'.glb'))for tier in ['Near','Far']};res=[]
# x1.56 leaves ample clear space from the original central z−2 joint; each post is on one slab.
for i in range(4):
 cx=1.56;cz=-.74-i*2.;coords=[(x,z)for x in np.linspace(-.044,.044,8)for z in np.linspace(-.053,.053,10)];hf={tier:np.array([elevation(v,cx+dx,cz+dz)for dx,dz in coords])for tier,v in meshes.items()};fit=np.median(hf['Near']);res.append({'actual_world_xz_m':[cx,cz],'foot_test_stations':len(coords),'seat_y_m':float(fit),'actual_foot_minus_surface_mm':{k:[float(((fit-v)*1000).min()),float(((fit-v)*1000).max())]for k,v in hf.items()},'4mm_wrong_raise_min_clearance_mm':float(np.min(fit+.004-hf['Near'])*1000)})
doc={'native_ref':'D-SIDEWALK-001 R4 actual visual, both tiers. Source y=.1 collision is deliberately not the measurement. Rigid face seats to actual micrograde; shallow numeric relief included. Does not establish target map placement or practical engineering.','source':{k:hashlib.sha256((h/('D-SIDEWALK-001-'+k+'.glb')).read_bytes()).hexdigest()for k in meshes},'post_seats':res};(E/'four-real-original-post-seats.json').write_text(json.dumps(doc,indent=2)+'\n')
lines=['[gd_scene load_steps=3 format=3]','[ext_resource type="PackedScene" path="res://art/PF_URB_BurnetCourt_2m.tscn" id="1"]','[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="2"]','[node name="BurnetCourtIndependentJoinFixture" type="Node3D"]']
for k in range(2):lines+=['[node name="OriginalR4Slab'+str(k+1)+'" parent="." instance=ExtResource("2")]','position = Vector3(0,0,'+str(-4*k)+')']
for k in range(3):lines+=['[node name="Section'+str(k+1)+'" parent="." instance=ExtResource("1")]','position = Vector3(1.56,0.100,'+str(res[k]['actual_world_xz_m'][1])+')','rotation = Vector3(0,1.57079632679,0)','start_post_seat_m = %.9f'%(res[k]['seat_y_m']-.1),'end_post_seat_m = %.9f'%(res[k+1]['seat_y_m']-.1),'end_post = '+('true' if k==2 else 'false')]
(r/'production/PF_Map001_BurnetCourt_ActualFourPostJoin.tscn').write_text('\n\n'.join(lines)+'\n');print([(round(q['seat_y_m'],7),q['actual_foot_minus_surface_mm'])for q in res])
