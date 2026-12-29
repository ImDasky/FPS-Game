from pathlib import Path
import numpy as np,json,hashlib

def from_guide(f,raw,native_reader,out,role,dim,count):
 # Native loader deliberately reorders triangles; match by exact three-position triangle geometry,
 # then restore UV2 to the correct original native indexed corner. Never rewrite a primary.
 import sys
 sys.path.insert(0,str(native_reader.parent));from native_chart_witness import native
 pos=[];uv=[];faces=[]
 for line in f.read_text().splitlines():
  el=line.split()
  if not el:continue
  if el[0]=='v':pos.append(list(map(float,el[1:])))
  if el[0]=='vt':uv.append(list(map(float,el[1:])))
  if el[0]=='f':faces.append([[int(x)-1 for x in v.split('/')] for v in el[1:]])
 pos=np.array(pos,dtype='<f4');pos[pos==0]=0.;uv=np.array(uv,dtype='<f4');faces=np.array(faces);tbl={}
 def vertex(v):return v.tobytes()
 for trip in faces:
  vs=[pos[i].tobytes() for i in trip[:,0]];key=tuple(sorted(vs));assert key not in tbl and len(set(vs))==3
  tbl[key]={p:tuple(uv[t]) for p,t in zip(vs,trip[:,1])}
 v,n,orig_uv,t,idx,_=native(raw);v=v.copy();v[v==0]=0.;vk=[x.tobytes() for x in v];new_src=list(range(len(v)));uv2=[];orig_first={};pairmap={};indices=[];reached=set()
 for ii,tri in enumerate(idx):
  pp=[vk[i] for i in tri];k=tuple(sorted(pp));assert k in tbl and k not in reached,(ii,k in tbl);reached.add(k);chart=tbl[k]
  for oid,kp in zip(tri,pp):
   oid=int(oid);key=(oid,chart[kp])
   if key not in pairmap:
    if oid not in orig_first:newid=oid;orig_first[oid]=chart[kp]
    else:newid=len(new_src);new_src.append(oid);uv2.append(chart[kp])
    pairmap[key]=newid
   indices.append(pairmap[key])
 assert len(reached)==len(tbl)==len(idx) and len(orig_first)==len(v);uv2=np.array([orig_first[i] for i in range(len(v))]+uv2,dtype='<f4');new_src=np.array(new_src,dtype='<u4');indices=np.array(indices,dtype='<u4')
 def write(p,b):p.write_bytes(b)
 out.mkdir(parents=True,exist_ok=True);p=out/(role+'.uv2plan');write(p,np.array([len(new_src),len(indices),dim[0],dim[1]],dtype='<u4').tobytes()+new_src.tobytes()+uv2.tobytes()+indices.tobytes())
 ix=indices.reshape(-1,3);a=uv2[ix[:,1]]-uv2[ix[:,0]];b=uv2[ix[:,2]]-uv2[ix[:,0]];area=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);assert (uv2>0.).all() and (uv2<1.).all() and min(area)>1.e-14
 return {'original_native_data_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'guide_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'true_original_triangles':len(idx),'source_vertices':len(v),'secondary_seam_splits':len(new_src)-len(v),'uv2_chart_count':count,'lightmap_atlas_px':dim,'min_uv2_doublearea':float(area.min()),'plan_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
