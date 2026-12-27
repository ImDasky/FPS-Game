"""Dovebank R4.1: physically shared glass/silver interface for the *already recovered* honest 6.10 mm layer.
The separate editable R1 glass and silver remain closed. In the production pair only, remove the duplicated
glass rear cap where it is backed by a real silver film. Form the exposed narrow annulus up to the real silver edge.
No fake environment card, downward tint or air gap. This is an original optical revision, not the missing R3."""
from pathlib import Path
import sys,hashlib,json,math
r,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=r/'source';assert sha(s/'part_io.py')=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240';assert sha(s/'form_wet_bay.py')=='6e648d6532239d0ade304906569169244ae59717fbbba2e95f6d128388404239'
sys.path.insert(0,str(s));import part_io as io,form_wet_bay as wet
def obj(p):
 vv=[];uu=[];nn=[];ff=[]
 for l in p.open():
  a=l.split()
  if a[0]=='v':vv.append(tuple(map(float,a[1:])))
  elif a[0]=='vt':uu.append(tuple(map(float,a[1:])))
  elif a[0]=='vn':nn.append(tuple(map(float,a[1:])))
  elif a[0]=='f':ff.append([tuple(int(y)-1 for y in x.split('/')) for x in a[1:]])
 return vv,uu,nn,ff
def write(far):
 lod='_LOD1' if far else '';name='SM_URB_PolishedMirrorFrontSheet'+lod+'_006.obj';sil='SM_URB_SealedBackSilver'+lod+'_006.obj'
 gv,gu,gn,gf=obj(r/'native'/name);sv,su,sn,sf=obj(r/'native'/sil);m=io.Mesh();z=.1112
 gcap=lambda v,row:all(abs(v[i][2]-z)<.0000001 for i,j,k in row)
 original_g=[row for row in gf if gcap(gv,row)];original_s=[row for row in sf if gcap(sv,row)]
 # Both existing planar caps have a single centre introduced only for the fan. Use the actual native perimeter points.
 def loops(v,rows):
  from collections import Counter
  cnt=Counter(tuple(sorted((e[0],f[0]))) for row in rows for e,f in zip(row,row[1:]+row[:1]));verts={u for (a,b),n in cnt.items() if n==1 for u in (a,b)}
  return {v[i] for i in verts}
 gl,sr=loops(gv,original_g),loops(sv,original_s);ns,ng=(2,2) if far else (6,7)
 def actual(coords,n,inset,rad):
  X,Y=wet.XM,wet.YM;expected=[tuple(round(x,7) for x in p) for p in io.contour(X[0]+inset,X[1]-inset,Y[0]+inset,Y[1]-inset,rad,z,n)];assert len(expected)==len(coords) and set(expected)==coords
  return expected,[side*2+j/n for side in range(4) for j in range(n+1)]
 outer,to=actual(gl,ng,.0015,.009);inner,ti=actual(sr,ns,.0017,.010)
 for row in gf:
  if gcap(gv,row):continue
  m.f.append([(m.add(m.p,gv[i]),m.add(m.u,gu[j]),m.add(m.n,gn[k])) for i,j,k in row])
 start=len(m.f)
 def tri(a,b,c):
  ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);assert ar< -1.e-12,('annular face not outward',ar,a,b,c)
  m.tri(a,b,c,1.25,[(x/1.25,y/1.25) for x,y,z in (a,b,c)])
 i=j=0;no,ni=len(outer),len(inner)
 while i<no or j<ni:
  na=to[i+1] if i+1<no else 8. if i<no else 9.;nb=ti[j+1] if j+1<ni else 8. if j<ni else 9.
  a,b=outer[i%no],inner[j%ni]
  if abs(na-nb)<1e-7:
   an,bn=outer[(i+1)%no],inner[(j+1)%ni];tri(a,bn,an);tri(a,b,bn);i+=1;j+=1
  elif na<nb:tri(a,b,outer[(i+1)%no]);i+=1
  else:tri(a,b,inner[(j+1)%ni]);j+=1
 io.OUT=out;rec=m.save(name);rec.update(removed_false_glass_air_triangles=len(original_g),added_true_outer_annulus_faces=len(m.f)-start,original_silver_faces_retained=len(original_s),outer_actual_vertices=no,silver_inlay_vertices=ni,actual_glass_body_z_m=[min(p[2] for p in m.p),max(p[2] for p in m.p)],source_sha256=sha(r/'native'/name));return rec
print(json.dumps([write(False),write(True)],indent=2))
