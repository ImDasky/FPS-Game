"""Read the actual before/after native ArrayMesh data, not merely a count or importer return code.
Match source triangles with orientation preserved and test the six original primary corner attributes.
Export offsets into original vertex data for any trustworthy UV2 plan; never accept missing small features."""
from pathlib import Path
import sys,json,collections
import numpy as np
def native(path):
 with path.open('rb') as f:
  def take(dt,n):return np.frombuffer(f.read(np.dtype(dt).itemsize*n),dtype=dt)
  n,ii,sec=take('<u4',3).astype(int);v=take('<f4',3*n).reshape(-1,3);normal=take('<f4',3*n).reshape(-1,3);uv=take('<f4',2*n).reshape(-1,2);t=take('<f4',4*n).reshape(-1,4);ix=take('<u4',ii).reshape(-1,3);u2=take('<f4',sec*2).reshape(-1,2);assert not f.read(1);return v,normal,uv,t,ix,u2
def tri_keymap(v,uv,ix):
 # Record exact IEEE float primary coordinates. An orientation-preserving cyclic canonicalization,
 # not spatial tolerance, prevents counting mirrored or shuffled primary geometry as matched.
 keys=np.concatenate((v,uv),axis=1).astype('<f4');keys[keys==0.]=0.;vs=[row.tobytes() for row in keys];hit={}
 for i,row in enumerate(ix):
  a,b,c=(vs[row[0]],vs[row[1]],vs[row[2]]);raw=[a+b+c,b+c+a,c+a+b];k=min(range(3),key=raw.__getitem__);idx=tuple(int(row[(k+s)%3]) for s in range(3));hit.setdefault(raw[k],[]).append((i,idx))
 return hit
def audit(raw,out):
 report={}
 for s in json.loads((raw/'actual-godot-native-autoroute.json').read_text()):
  k=s['role'];v,n,u,t,i,_=native(raw/(k+'.before'));x,m,w,g,j,uv2=native(raw/(k+'.after'));ref=tri_keymap(v,u,i);dst=tri_keymap(x,w,j)
  missing=sum(max(0,len(vv)-len(dst.get(z,[]))) for z,vv in ref.items());extra=sum(max(0,len(vv)-len(ref.get(z,[]))) for z,vv in dst.items());old=[];new=[]
  for z in ref.keys()&dst.keys():
   for l,r in zip(ref[z],dst[z]):old.extend(l[1]);new.extend(r[1])
  old=np.asarray(old);new=np.asarray(new);ns=float(np.max(np.abs(n[old]-m[new])));tan=float(np.max(np.abs(t[old]-g[new])));a=uv2[j[:,1]]-uv2[j[:,0]];b=uv2[j[:,2]]-uv2[j[:,0]];area=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);report[k]=dict(s,exact_primary_pos_uv0_signed_faces_matched=len(old)//3,missing_source_faces=missing,unexpected_faces=extra,max_normal_component_delta_on_shared_native_corners=ns,max_tangent_component_delta_on_shared_native_corners=tan,zero_area_unsigned_uv2=int((area<=1e-14).sum()),unbounded_sec_coords=int((np.min(uv2,axis=1)<0).sum()+(np.max(uv2,axis=1)>1).sum()))
 out.write_text(json.dumps({'scope':'Direct Godot 4.8 source mesh before and automatic unwrap in duplicate. Missing or non-equivalent basis is held; no presumed preservation. Tiny negative/positive zero positions normalized for equality; no numerical geometric tolerance.','roles':report},indent=2)+'\n')
if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
