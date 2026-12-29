"""Independent full native vertex read; measure the literal source scan on GLB positions and reject flat/wrong registered alternatives. This is a verification of physical relief, not an art benchmark."""
from pathlib import Path
import json,sys,struct,hashlib
import numpy as np
from PIL import Image
r,height=map(Path,sys.argv[1:3]);b=height.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()=='d54dd22898dad16420a280b9b991dbe7f2e34e08'
im=np.asarray(Image.open(height)).astype(float)/65535.;avg=im.mean()
def sample(x,z):
 X=np.mod(x*.4,1)*2048-.5;Y=np.mod(z*.4,1)*2048-.5;i=np.floor(X).astype(int);k=np.floor(Y).astype(int);w=X-i;t=Y-k;i%=2048;k%=2048
 h=(im[k,i]*(1-w)+im[k,(i+1)%2048]*w)*(1-t)+(im[(k+1)%2048,i]*(1-w)+im[(k+1)%2048,(i+1)%2048]*w)*t
 d=np.clip((8-np.maximum(abs(x),abs(z)))/.2,0,1);return (h-avg)*.005*(d*d*(3-2*d))
result={}
for tier in ['Near','Far']:
 p=r/'production'/f'HenshawCrossing-{tier}.glb';b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);prim=j['meshes'][0]['primitives'][0];bin=b[28+n:]
 def fetch(name,N):a=j['accessors'][prim['attributes'][name]];v=j['bufferViews'][a['bufferView']];return np.frombuffer(bin,'<f4',count=a['count']*N,offset=v['byteOffset']).reshape(-1,N).astype(float)
 x,y,z=fetch('POSITION',3).T;uv=fetch('TEXCOORD_0',2);expected=sample(x,z);mismatch=np.abs(y-expected);edges=(np.maximum(abs(x),abs(z))>=8.-.0000001);wrongflat=np.abs(expected)>.00004;shifted=np.abs(sample(x+.63,z)-expected)>.00004
 assert max(mismatch)<.00001 and np.all(y[edges]==0) and np.mean(wrongflat)>.4 and np.mean(shifted)>.4 and np.max(np.abs(uv-np.column_stack((x*.4,z*.4))))<1.e-6
 result[tier]={'direct_original_scan_positions':len(x),'max_y_difference_m':float(max(mismatch)),'depth_range_m':float(np.ptp(y)),'ports_zero_height':int(edges.sum()),'wrong_flat_rejected':int(wrongflat.sum()),'wrong_shifted_photo_rejected':int(shifted.sum())}
out=r/'evidence/independent-photo-registration.json';out.write_text(json.dumps(result,indent=2)+'\n');print(result)
