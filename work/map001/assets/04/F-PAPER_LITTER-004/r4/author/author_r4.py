"""R4, targeted topological revision to R3's editable source.
Only the final 2.7 mm of the former punched ticket are changed. Near / far originals
are made from precisely the prior source; intermediate knots refine two torn lands.
The complete paper field, typography and front maps are untouched; the exposed
fracture gets a thin convex *mesh* lip and a narrow unprinted-stock atlas swatch.
"""
from pathlib import Path
import author_ticket as r
import math,numpy as np,json,hashlib,collections
from PIL import Image
P=Path(__file__).resolve().parents[1]; PROD=P/'production'; M=PROD/'meshes'; TEX=PROD/'textures'; W=r.W
# x delta (in mm) along the old tangent of the short torn end: two tongues ending in
# frayed/unseated bridges, separated by long stretches of untouched perforation.
lands=[[(.032,0),(.061,.07),(.078,.21),(.089,.49),(.103,.38),(.115,.53),(.124,-.48),(.137,-.73),(.148,-.40),(.163,-.46),(.179,-.18),(.198,-.07),(.222,0)],
       [(.42,0),(.462,-.03),(.473,.17),(.488,.28),(.509,.50),(.523,.46),(.534,.16),(.546,-.69),(.559,-.63),(.569,-.35),(.584,-.51),(.608,-.17),(.632,0)]]
def land(v):
 return sum(float(np.interp(v,[x for x,y in l],[y for x,y in l],left=0,right=0)) for l in lands)
def weight(v):return min(1.,max(0.,1.-abs(v-.122)/.091)+max(0.,1.-abs(v-.535)/.112))
def basis(u,v):
 e=.00012;du=r.field(min(1,u+e),v)-r.field(max(0,u-e),v);dv=r.field(u,min(1,v+e))-r.field(u,max(0,v-e))
 uhat=du/np.linalg.norm(du);n=np.cross(du,dv);return uhat,n/np.linalg.norm(n)
def point(u,v):
 p=r.field(u,v)
 if u<=.965:return p
 w=min(1.,max(0.,(u-.965)/.035));w=w*w*(3-2*w);tu,n=basis(u,v)
 return p+w*(tu*land(v)*.001 + n*(.19*weight(v)+.06*land(v))*.001)
def geom(tier):
 # Recover the EXACT R3 native values outside the touched 2.7 mm strip; never
 # recompute their normals from a finer finite difference and inadvertently alter it.
 core=r.mesh(tier);origf=M/core['obj'];rawv=[];rawn=[]
 for ln in origf.open():
  if ln.startswith('v '):rawv.append([float(e) for e in ln.split()[1:]])
  if ln.startswith('vn '):rawn.append([float(e) for e in ln.split()[1:]])
 rawv=np.array(rawv);rawn=np.array(rawn)
 us,vs=r.samples(tier);nu=len(us);nv=len(vs);ct=lambda i,j:j*nu+i
 defined=[(float(u),float(v)) for v in vs for u in us]
 new=[];keysets=[a for l in lands for a,b in l] if tier=='Near' else [.061,.103,.124,.148,.198,.473,.509,.546,.584,.632]
 ridges=[]
 for j in range(nv-1):
  mid=[]
  for v in sorted(set(round(float(v),6) for v in keysets if vs[j]+.0004<v<vs[j+1]-.0004)):
   ix=len(defined);defined.append((1.,float(v)));mid.append(ix)
  ridges.append([ct(nu-1,j),*mid,ct(nu-1,j+1)])
 off=len(defined);u0=np.array([x[0] for x in defined]);v0=np.array([x[1] for x in defined])
 mu=np.array([point(*c) for c in defined]);baseN=[];tang=[]
 for u,v in defined:
  e=.00012;du=point(min(1,u+e),v)-point(max(0,u-e),v);dv=point(u,min(1,v+e))-point(u,max(0,v-e));n=np.cross(du,dv);baseN.append(n/np.linalg.norm(n));tang.append(du/np.linalg.norm(du))
 baseN=np.array(baseN);tang=np.array(tang);th=(.15+.018*u0**8*abs(np.sin(math.pi*v0*5)))/1000
 front=mu+baseN*th[:,None]/2;back=mu-baseN*th[:,None]/2
 for i,(u,v) in enumerate(defined[:nu*nv]):
  if u<=.965:front[i]=rawv[i];back[i]=rawv[nu*nv+i];baseN[i]=rawn[i]
 vert=[*front,*back];uv=[r.material_uv(u,v,side) for side in (0,1) for u,v in defined]
 nr=[*baseN,*(-baseN)];tris=[]
 def fadd(f,tu,part):tris.append((tuple(f),tuple(tu),part))
 def tops(fs):
  for f in fs:
   fadd(f,f,'face');g=tuple(i+off for i in f[::-1]);fadd(g,g,'face')
 for j in range(nv-1):
  for i in range(nu-1):
   a,b,c,d=ct(i,j),ct(i+1,j),ct(i+1,j+1),ct(i,j+1)
   if i==nu-2:
    chain=ridges[j]
    if tier=='Near':tops([(a,chain[k],chain[k+1]) for k in range(len(chain)-1)] +[(a,chain[-1],d)])
    else:
     # The coarse LOD must not fan across a concave torn bay: choose the valid
     # zipper pivot that best follows the transported front AND reverse normals.
     opts=[]
     for pivot in range(len(chain)):
      fs=[(a,chain[k],chain[k+1]) for k in range(pivot)]+[(a,chain[pivot],d)]+[(d,chain[k],chain[k+1]) for k in range(pivot,len(chain)-1)]
      scores=[]
      for f in fs:
       normal=sum((baseN[i] for i in f))/3;normal/=np.linalg.norm(normal)
       for surf in (front,back):
        geo=np.cross(surf[f[1]]-surf[f[0]],surf[f[2]]-surf[f[0]]);scores.append(float(geo@normal)/np.linalg.norm(geo))
      opts.append((min(scores),fs))
     score,fs=max(opts,key=lambda p:p[0]);assert score>.40,(j,score);tops(fs)
   elif (i+j)%2==0:tops([(a,b,c),(a,c,d)])
   else:tops([(a,b,d),(b,c,d)])
 right=[ridges[0][0]]+[i for chain in ridges for i in chain[1:]]
 mids={}
 for a in right:
  v=v0[a];w=weight(v)
  # Neutral exposed sheet lip, largest .147 mm normal-plane extrusion in these two
  # torn tabs, smaller .042 mm elsewhere. Produces a visible uninked fracture bevel.
  dist=(.042+.105*w)*.001
  pos=mu[a]+baseN[a]*th[a]*(.04+.07*w)+tang[a]*dist
  mids[a]=len(vert);vert.append(pos)
 loop=[ct(i,0) for i in range(nu)]+right[1:]+[ct(i,nv-1) for i in range(nu-2,-1,-1)]+[ct(0,j) for j in range(nv-2,0,-1)]
 def suv(x,y): # local thickness y=0 back / 1 front, middle atlas free from both ink skins.
  uv.append((float(x),.4950+.0092*float(y)));return len(uv)-1
 for j,a in enumerate(loop):
  b=loop[(j+1)%len(loop)];am=mids.get(a);bm=mids.get(b)
  if am is not None and bm is not None: xa=.014+.972*v0[a]; xb=.014+.972*v0[b]
  else:xa=.198;xb=.212
  midy=.54
  sets=[]
  if am is not None and bm is not None:sets=[(a,am,bm),(a,bm,b),(am,a+off,b+off),(am,b+off,bm)]
  elif am is not None:sets=[(a,am,b),(am,b+off,b),(am,a+off,b+off)]
  elif bm is not None:sets=[(a,a+off,b+off),(a,b+off,bm),(a,bm,b)]
  else:sets=[(a,a+off,b+off),(a,b+off,b)]
  lm={a:(xa,1),b:(xb,1),a+off:(xa,0),b+off:(xb,0)}
  if am is not None:lm[am]=(xa,midy)
  if bm is not None:lm[bm]=(xb,midy)
  for f in sets:fadd(f,[suv(*lm[k]) for k in f],'edge')
 V=np.array(vert);V[:,1]-=min(V[:,1]);F=[f for f,uv,part in tris]
 edge=collections.Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in F for i in range(3));assert set(edge.values())=={2}
 out=['# F-PAPER_LITTER-004 R4: 2 local adaptive torn lands and convex cut-paper lip. Original, editable, SI m; +Y up, -Z forward.','o TransferStub_'+tier]+['v %.8f %.8f %.8f'%tuple(v) for v in V]+['vt %.7f %.7f'%x for x in uv]
 faces=[];cross=[]
 for f,t,part in tris:
  cr=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]);cross.append(cr);assert np.linalg.norm(cr)>1e-13
  if part=='face':ni=f
  else:ni=[len(nr)]*3;nr.append(cr/np.linalg.norm(cr))
  faces.append('f '+' '.join('%d/%d/%d'%(a+1,b+1,c+1) for a,b,c in zip(f,t,ni)))
 out+=['vn %.7f %.7f %.7f'%tuple(v) for v in nr]+['s 1']+faces
 file=M/('SM_URB_TransferStub_004_'+tier+'.obj');file.write_text('\n'.join(out)+'\n')
 return {'tier':tier,'obj':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'bytes':file.stat().st_size,'triangles':len(tris),'vertices':len(V),'paired_skin_vertices':off,'unaltered_dry_field_stop_u':.965,'tear_boundary_sites':len(right),'bevel_only_vertices':len(mids),'closure_min_edge_incidence':min(edge.values()),'closure_max_edge_incidence':max(edge.values()),'bbox_mm':list((V.max(0)-V.min(0))*1000),'solid_volume_mm3':float(sum(np.dot(V[f[0]],c)/6 for f,c in zip(F,cross))*1e9),'shell_thickness_mm':[float(th.min()*1000),float(th.max()*1000)],'lip_outset_range_mm':[.042,.147]}
def edgemaps():
 # Start with the exact original front/backs, then alter only the formerly unused
 # central rim strip and the distal 2.7 mm of the back face. No generic noisy overlay.
 for fn in sorted(TEX.glob('*.png')):
  name=fn.name;mode='L' if 'Roughness' in name else 'RGB';im=Image.open(fn).convert(mode);base=np.array(im);buff=base.copy();wi=1024
  for x in range(wi):
   v=(x/wi-.014)/.972;fr=weight(v);wave=.5+.5*math.sin(73*v+11*math.sin(14*v));u=land(v)
   for py in range(506,518):
    y=(517-py)/11;cross=.5+.5*math.cos(2.7+y*4);grain=(fr*(1-.35*wave)*cross)
    if 'BaseColor' in name:buff[py,x]=np.clip(np.array([216,205,178])+np.array([15,16,14])*grain+np.array([3.0,2.,1.])*y,0,255)
    elif 'Roughness' in name:buff[py,x]=int(216+12*grain)
    else:buff[py,x]=[round(127.5+fr*3*math.sin(45*v)),round(127.5+fr*3*(2*y-1)),255]
  # The front/back islands oppose handedness. Right edge in world = leftmost few
  # percent of the reverse island. The paper-stock halo is confined to two real tabs.
  for y in range(523,1013):
   v=1-(y-523)/489;w=weight(v)
   if w<=0:continue
   for x in range(9,41):
    amt=w*max(0,1-(x-9)/30)**2
    if 'BaseColor' in name:buff[y,x]=np.clip(buff[y,x].astype(float)+np.array([9,9,6])*amt,0,255)
    elif 'Roughness' in name:buff[y,x]=int(min(255,int(buff[y,x])+7*amt))
  # Preserve source bytes and albedo pixels outside the edit exactly (no requantization).
  Image.fromarray(buff).save(fn,optimize=True)
if __name__=='__main__':
 r.textures(); old={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in TEX.glob('*.png')}; edgemaps()
 tiers=[geom(k) for k in ('Near','Far')]
 (P/'proof/source-build.json').write_text(json.dumps({'asset':'F-PAPER_LITTER-004','revision':'R4','parent_core_commit':'bbb530aef9921cd6dc3169a37f64d7fe69c85759','parent_texture_hashes':old,'tiers':tiers},indent=2)+'\n');print(tiers)
