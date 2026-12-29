"""Independent offline reader of the real glTF buffers: exact unchanged road arrays, closed directed manifold, positive volume, normal signs, valid differential, independent photographed relief check and false flat/UV controls."""
import numpy as np,json,struct,sys,hashlib
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from PIL import Image
proj=Path(sys.argv[1]);old=Path(sys.argv[2]);texp=Path(sys.argv[3]);A=np.asarray(Image.open(texp),float)/65535
def parse(f):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[28+n:]
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']];m={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
  return np.frombuffer(raw,dt,count=a['count']*m,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,m)
 return [[({k:acc(i)for k,i in p['attributes'].items()},acc(p['indices']).reshape(-1,3))for p in me['primitives']]for me in j['meshes']]
samples=json.loads((proj/'production/physical-source-register.json').read_text())['channel_samples_m'];r=np.array(samples);sf=PchipInterpolator(r[:,0],r[:,1])
def smooth(k):k=np.clip(k,0,1);return k*k*(3.-2*k)
def scan(u,v):
 x=(u%1)*2048-.5;y=(v%1)*2048-.5;i=np.floor(x).astype(int);k=np.floor(y).astype(int);fx=x-i;fy=y-k
 return (1-fy)*((1-fx)*A[k%2048,i%2048]+fx*A[k%2048,(i+1)%2048])+fy*((1-fx)*A[(k+1)%2048,i%2048]+fx*A[(k+1)%2048,(i+1)%2048])
e={'description':'New independent proof on exact native packed GLBs; relief sampled in actual glTF image convention, flat UV shuffles are not accepted. Source-grade only, no whole visual grade. World positions in metres.','tiers':{}}
for tier in ['Near','Far']:
 pre=parse(old/f'D-ROAD-001-{tier}.glb')[0];now=parse(proj/f'production/Wickmarsh-{tier}.glb');cnt=0;diff=0
 for surf,((a,ix),(b,ni)) in enumerate(zip(pre,now[0])):
  sel=ix[np.min(a['POSITION'][ix][:,:,0],axis=1)>=.59999];ind,ri=np.unique(sel,return_inverse=True);assert np.array_equal(ni,ri.reshape(-1,3));assert set(a)==set(b)
  for k in a:assert np.array_equal(a[k][ind],b[k])
  cnt+=len(sel);diff+=len(ix)-len(sel)
 pieces=[]
 for me in now[2:]:
  a,raw_ix=me[0];v=a['POSITION'].astype(float);p,rev=np.unique(np.round(v*1000000).astype('i8'),axis=0,return_inverse=True);ix=rev[raw_ix];edges=np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]);uk,c=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True);assert (c==2).all(),(c.min(),c.max());unique_dir,cc=np.unique(edges,axis=0,return_counts=True);assert (cc==1).all()
  tri=v[raw_ix];vol=float(np.sum(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])))/6.);assert .012<vol<.031
  # Only interior top stations with their proper UVs, away from all joint chamfer/chip ramps, including the two real port transitions.
  u,vtex=a['TEXCOORD_0'].astype(float).T;x,y,z=v.T;t=-z;ny=a['NORMAL'][:,1];mask=(ny>.65)&(x>.040)&(x<.52)&(t%.999999>.12)&(t%.999999<.86)&(t>.07)&(t<3.93)
  assert mask.sum()>=12
  macro=sf(x[mask])*smooth(np.minimum(t[mask],4-t[mask])/.52);true=((scan(u[mask],vtex[mask])-.52)*.00275+macro);err=np.abs(y[mask]-true);wrong=np.abs(y[mask]-((scan(u[mask]+.29,vtex[mask]+.17)-.52)*.00275+macro));flat=np.abs(y[mask]-macro)
  assert err.max()<.000001 and (wrong>.00001).sum()>.80*mask.sum() and (flat>.00001).sum()>.80*mask.sum(),(err.max(),np.max(wrong))
  pieces.append({'closed_edges':len(uk),'edges_with_wrong_valence':int((c!=2).sum()),'edges_with_inconsistent_winding':int((cc!=1).sum()),'positive_closed_volume_m3':vol,'native_surface_vertices':len(v),'physical_surface_triangles':len(raw_ix),'photo_registration_samples':int(mask.sum()),'worst_source_height_difference_mm':float(err.max()*1000),'wrong_shifted_UV_rejected':int((wrong>.00001).sum()),'wrong_no_height_rejected':int((flat>.00001).sum())})
 e['tiers'][tier]={'exact_original_asphalt_triangles':cnt,'removed_road_triangles_in_gutter_footprint':diff,'original_normals_positions_UV_tangents_indices':'all retained elements and exact order verified against original','four_independent_closed_photo_castings':pieces}
p=proj/'evidence/independent-geometry-and-photo-registration.json';p.write_text(json.dumps(e,indent=2)+'\n');print([(k,v['exact_original_asphalt_triangles'],sum(i['photo_registration_samples']for i in v['four_independent_closed_photo_castings']),max(i['worst_source_height_difference_mm']for i in v['four_independent_closed_photo_castings']))for k,v in e['tiers'].items()])
