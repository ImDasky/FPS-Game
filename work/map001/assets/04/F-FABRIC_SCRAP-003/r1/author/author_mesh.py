from pathlib import Path
import numpy as np,collections,math,json,hashlib
from weave import *
D=Path(__file__).resolve().parents[1];P=D/'production'
def num(q,k):
 v=(('%.'+str(k)+'f')%float(q)).rstrip('0').rstrip('.');return '0' if v in ('-0','','-') else v
def build(lod,flat,path):
 V=[];N=[];F=[];UV=[];G=[];roles=[];bounds=[]
 for g,numy in [('warp',NW),('weft',NF)]:
  for j in range(numy):
   pts=samples(g,j,lod);ns=5 if lod=='Near' else 4
   lane=j if g=='warp' else NW+j;role=f'{g}_{j:02d}';start=len(V);fc=len(F);bases=[];ur=[]
   for k,t in enumerate(pts):
    c,nn,a,b,lo,hi=yarn(t,g,j,flat);m1=yarn(t+.016,g,j,flat)[0];m0=yarn(t-.016,g,j,flat)[0];tng=un(m1-m0);wd=un(np.cross(tng,nn));hn=un(np.cross(wd,tng))
    if hn@nn<0:hn=-hn
    ring=[];u=(t-lo)/(hi-lo);ur.append(.008+.984*u)
    # Tone follows the original physical twist. Ends are squashed/fanned slightly, not knife-sharp sheets.
    for h in range(ns):
     ac=2*pi*h/ns;sv=math.sin(ac);cv=math.cos(ac);w=a*cv;v=b*sv
     ring.append(len(V));V.append((c+wd*w+hn*v)/1000.);N.append(un(wd*cv/a+hn*sv/b))
    bases.append(ring)
   def tc(u,theta):return(u,(lane+.08+.84*theta)/(NW+NF))
   for k in range(len(bases)-1):
    for h in range(ns):
     i=(h+1)%ns;ids=[bases[k][h],bases[k][i],bases[k+1][i],bases[k+1][h]];tx=[tc(ur[k],h/ns),tc(ur[k],(h+1)/ns),tc(ur[k+1],(h+1)/ns),tc(ur[k+1],h/ns)]
     for tr in ((0,1,2),(0,2,3)):F.append([ids[ix] for ix in tr]);UV.append([tx[ix] for ix in tr]);G.append(role)
   # Flat yarn end tucked inside a narrow taper. Add true caps, no open doublesided strip.
   for k,sg in ((0,-1),(-1,1)):
    ring=bases[k];c=np.mean([V[v] for v in ring],axis=0);axis=un(np.mean([V[z] for z in bases[1 if k==0 else -1]],axis=0)-np.mean([V[z] for z in bases[0 if k==0 else -2]],axis=0));center=len(V);V.append(c);N.append(axis*sg)
    for h in range(ns):
     i=(h+1)%ns;ix=[center,ring[i],ring[h]] if sg==-1 else [center,ring[h],ring[i]]
     ut=ur[k];u0=.005 if k==0 else .995
     tx=[tc(u0,.51),tc(ut,.17+.54*(h/ns)),tc(ut,.17+.54*((h+1)/ns))];F.append(ix);UV.append(tx);G.append(role)
   # Verify winding in isolated signed volume. Native normals on end caps will be split separately on output.
   V1=np.array(V);f=np.array(F[fc:]);v=V1[f];volume=np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
   if volume<0:
    for i in range(fc,len(F)):F[i]=F[i][::-1];UV[i]=UV[i][::-1]
   roles.append({'role':role,'triangles':len(F)-fc,'longitudinal_rings':len(bases),'length_range_mm':[pts[0],pts[-1]],'closed_volume_mm3':abs(volume)*1e9})
 V=np.array(V);V[:,1]-=min(V[:,1]);norm=np.array(N);up=[];ut={};corner=[];normtable=[];ni={}
 def nget(n):
  q=tuple(round(float(k),6) for k in n)
  if q not in ni:ni[q]=len(normtable)+1;normtable.append(q)
  return ni[q]
 for idx,(f,tex,g) in enumerate(zip(F,UV,G)):
  tri=V[f];face_normal=un(np.cross(tri[1]-tri[0],tri[2]-tri[0]));xx=[]
  # End cap shares geometry but its face normals do not blend across the cut.
  is_endcap=g and np.min([float(np.dot(norm[k],face_normal)) for k in f])<.13
  for k,uv in zip(f,tex):
   q=tuple(round(float(z),6) for z in uv)
   if q not in ut:ut[q]=len(up)+1;up.append(q)
   xx.append(f'{k+1}/{ut[q]}/{nget(face_normal if is_endcap else norm[k])}')
  corner.append('f '+' '.join(xx))
 out=['# Original native editable torn jute webbing: each individual warp/weft is a real closed native mesh shell.','o WrenCourtWebbing_'+lod]+['v '+' '.join(num(q,8) for q in v) for v in V]+['vt '+' '.join(num(q,6) for q in uv) for uv in up]+['vn '+' '.join(num(q,5) for q in v) for v in normtable]+['s 1'];last=''
 for row,g in zip(corner,G):
  if g!=last:out.append('# yarn '+g);last=g
  out.append(row)
 path.write_text('\n'.join(out)+'\n')
 return {'tier':lod,'role':'ground_flat_no_turn' if flat else 'genuinely_turned_tail_and_woven_full_geometry','path':str(path.relative_to(D)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'closed_individual_yarns':len(roles),'triangles':len(F),'vertices':len(V),'bbox_mm_xyz':list(np.ptp(V,axis=0)*1000),'lowest_contact_count_0p20mm':int(np.sum(V[:,1]<.0002)),'roles':roles}
r=[build(t,False,P/'meshes'/('SM_URB_WrenJuteWebbing_003_'+t+'.obj')) for t in ('Near','Far')];r.append(build('Near',True,D/'proof/UnturnedWeaveControl.obj'));(D/'proof/source-meshes.json').write_text(json.dumps({'asset':'F-FABRIC_SCRAP-003','construction':'11 warp and 20 weft real closed yarns, genuine spaces between cords; offsets in physical cloth coordinates; no alpha required','meshes':r},indent=2)+'\n');print([(a['tier'],a['triangles'],a['bytes'],a['bbox_mm_xyz']) for a in r])
