from pathlib import Path
import numpy as np,json,hashlib,sys
# Intersect vertical lines with actual native-axis OBJ triangles, by author component name.
def obj(p):
 vs=[];G={};now=None
 for ln in p.read_text().splitlines():
  w=ln.split()
  if not w:continue
  if w[:2]==['#','component']:now=w[2];G[now]=[]
  if w[0]=='v':vs.append(list(map(float,w[1:4])))
  if w[0]=='f':G[now].append([int(s.split('/')[0])-1 for s in w[1:]])
 V=np.array(vs);return {k:V[np.array(v)]for k,v in G.items()}
def levels(t,x,z):
 p=t[:,:,[0,2]];a=p[:,0];b=p[:,1]-a;c=p[:,2]-a;l=[x,z]-a;d=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 ok=np.abs(d)>1e-10;u=np.zeros(len(t));v=u.copy();u[ok]=(l[ok,0]*c[ok,1]-l[ok,1]*c[ok,0])/d[ok];v[ok]=(b[ok,0]*l[ok,1]-b[ok,1]*l[ok,0])/d[ok]
 ok&=(u>=-1e-10)&(v>=-1e-10)&(u+v<=1+1e-10);y=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+v*(t[:,2,1]-t[:,0,1])
 return np.unique(np.round(y[ok],7))
def calc(R):
 out={}
 for lod in ['Near','Far']:
  f=R/'production/Map001/Props/C-TABLE-003/meshes'/f'SM_Sella_wood_{lod}.obj';q=obj(f)
  stations=[]
  for sx in [-1,1]:
   for sz in [-1,1]:
    post=q['taper_stile_'+str(sx)+'_'+str(sz)];top=q['top_field_lamella_'+str(1 if sz==1 else 0)]
    for dx in [-.0097,-.0033,.0059,.0101]:
     for dz in [-.0086,-.0021,.0068]:
      x=.425*sx+dx;z=.117*sz+dz;pl=levels(post,x,z);tl=levels(top,x,z);assert len(pl)>=2 and len(tl)>=2,(x,z,pl,tl)
      stations.append((tl.min()-pl.max())*1000)
  out[lod]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'measured_seat_pairs':len(stations),'gap_mm_min_max':[min(stations),max(stations)]}
 return out
if __name__=='__main__':
 R=Path(sys.argv[1]);r=calc(R);print(r);out=Path(sys.argv[2]);out.write_text(json.dumps({'asset':'C-TABLE-003','measured_drawer_console_top_against_four_stiles':r,'note':'Positive separation is not a seat. No visual claim.'},indent=2)+'\n')
