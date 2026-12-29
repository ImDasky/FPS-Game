"""Emit *only* an unshipped UV2 guide from the original mathematical headstone profiles. The actual
primary source mesh remains authoritative. Godot-native triangles are then matched to the guide by
their three exact uncompressed positions. Three developed bands + six cap charts, never planar box wrap."""
from pathlib import Path
import sys,hashlib,json
import numpy as np
author,stock,helpers,prior,guide,raw,nativeutil,out=map(Path,sys.argv[1:]);sys.path.insert(0,str(nativeutil.parent));from native_chart_witness import native
sh=lambda b:hashlib.sha256(b).hexdigest();s=author.read_text();assert sh(author.read_bytes())=='b9e41fa0055cd36d33c3a77f8c71759f4ebe10b6acedf4780282c67164dc02b7'
a="    Q(mesh,pts,A,(0,hy,hz))";assert s.count(a)==1;s=s.replace(a,"""    wid=max(bounds(j,0.)[1]-bounds(j,0.)[0],bounds(j,1.)[1]-bounds(j,1.)[0]);au=[ss[i],ss[i+1],ss[i+1],ss[i]];dv=[cum[k],cum[k],cum[k+1],cum[k+1]]
    A=[((7+166*j+vv*wid*135.)/512.,(7+q*135.)/256.) for vv,q in zip(au,dv)];Q(mesh,pts,A,(0,hy,hz))""");b="T(mesh,pts,[(pp[2]/2+.25,pp[1]/2.+.08*j) for pp in pts],(side,0,0))";assert s.count(b)==1;s=s.replace(b,"T(mesh,pts,[((7+166*j+(0 if side<0 else 64)+(pp[2]-.012)*135.)/512.,(184+(pp[1]-2.219)*135.)/256.) for pp in pts],(side,0,0))")
s=s.replace("for k,f in [('Near',False),('Far',True)]","for k,f in [('Near',False)]")
sys.argv=[str(author),str(helpers),str(prior),str(stock),str(guide)];exec(compile(s,str(author),'exec'),{'__name__':'__main__'})
f=guide/'native/SM_URB_WicklowRakedHeadstoneCourse_008.obj';pos=[];uv=[];faces=[]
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
out.mkdir(parents=True,exist_ok=True);p=out/'RakedHeadstoneCourse.uv2plan';write(p,np.array([len(new_src),len(indices),512,256],dtype='<u4').tobytes()+new_src.tobytes()+uv2.tobytes()+indices.tobytes())
ix=indices.reshape(-1,3);a=uv2[ix[:,1]]-uv2[ix[:,0]];b=uv2[ix[:,2]]-uv2[ix[:,0]];area=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);assert (uv2>0.).all() and (uv2<1.).all() and min(area)>1.e-14
rec={'original_authoring_sha256':sh(author.read_bytes()),'reference_native_data_sha256':sh(raw.read_bytes()),'editor_uv2_guide_sha256':sh(f.read_bytes()),'true_original_triangles':int(len(idx)),'source_vertices':len(v),'required_secondary_seam_splits':len(new_src)-len(v),'uv2_chart_count':9,'dimensioned_lightmap_hint':[512,256],'packing':'Three isolated physically developed extrusions + individually projected left/right cap. Each block has one 166px column, sleeve starts at (7,7), 135px per metre. Caps start at y=184 with separate x offsets 0 and 64. Real geometric primary data never rewritten by this guide.','min_unsigned_uv2_double_area':float(area.min()),'max_unsigned_uv2_double_area':float(area.max()),'plan_sha256':sh(p.read_bytes()),'exhaustive_face_to_face_mapping':True}
(out/'RakedHeadstoneCourse-plan-report.json').write_text(json.dumps(rec,indent=2)+'\n');print(rec)
