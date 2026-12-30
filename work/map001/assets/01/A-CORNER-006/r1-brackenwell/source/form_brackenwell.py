"""Original Brackenwell 0.5m reentrant wainscot corner, exact prior Briarwell profile/socket and original scanned plaster. Static fictional environment, not real construction."""
from pathlib import Path
import hashlib,json,math,sys
import numpy as np
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True)
height,origin=map(Path,sys.argv[1:3]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(origin)=='d16306798511462c29b17f9b6e12d0b03df84c76932ba995b2919c4b05810529'
# Reuse the unchanged prior validated closed-mesh topology and original height reader and wood profile tool, not prior meshes.
args=sys.argv[:];sys.argv=['form',str(height),str(N)];ctx={};src=origin.read_text().split('roles={}')[0];exec(compile(src,str(origin),'exec'),ctx);sys.argv=args
Mesh=ctx['Mesh'];uvproject=ctx['uvproject'];polygon=ctx['polygon_tris'];extrude=ctx['extrude'];panel=ctx['panel'];H=ctx['H'];mapcoord=ctx['map_coordinates'];roles={}
def write(m,name):
 p=N/f'SM_URB_Brackenwell{name}_006.obj';u,ix=np.unique(np.round(np.asarray(m.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Original Brackenwell reentrant datum-compatible dado return.\n')
  for x in m.v:f.write('v %.8f %.8f %.8f\n'%tuple(x))
  for a in u:f.write('vt %.8f %.8f\n'%tuple(a))
  prev=None
  for tri,uv,sm in zip(m.f,ix.reshape(-1,3),m.sm):
   if sm!=prev:f.write('s '+(str(sm)if sm else'off')+'\n');prev=sm
   f.write('f '+' '.join(f'{v+1}/{t+1}'for v,t in zip(tri,uv))+'\n')
 roles[name]={'file':p.name,'sha256':sha(p),'triangles':len(m.f),'vertices':len(m.v),'parts':m.parts}
# Local +X incoming, +Z outgoing; original outgoing RY=-90° transforms local +Z into global -X.
# Every profile point has a physical miter at (0.5-depth, depth), so two shapes share only the true miter boundary.
def ring(stage,y,d):return (0.,y,d)if stage==0 else(.5-d,y,d)if stage==1 else(.5-d,y,.5)
def local(v,seg):
 v=np.asarray(v).copy()
 if seg==0:v[:,0]+=2.;return v
 return np.column_stack((v[:,2]-.5,v[:,1],.5-v[:,0]))
def sweep(m,name,profile,tile=.8,phase=(0,0),grain='x'):
 p,cap=polygon(profile);n=len(p);v=np.array([ring(s,y,d)for s in range(3)for y,d in p]);f=[];uv=[];sm=[]
 for q in cap:
  for side in [0,2]:
   tri=[side*n+i for i in (q[::-1]if side==0 else q)];f.append(tri);uv.extend(uvproject(local(v,0 if side==0 else 1),[tri],grain,phase,tile));sm.append(0)
 for stage in [0,1]:
  for i in range(n):
   j=(i+1)%n;a=stage*n+i;b=stage*n+j;c=(stage+1)*n+j;d=(stage+1)*n+i
   ts=[(a,b,c),(a,c,d)];f.extend(ts);uv.extend(uvproject(local(v,stage),ts,grain,phase,tile));sm.extend([0,0])
 m.part(name,v,f,uv,sm)
def attach(target,tmp,rotate=False):
 v=np.array(tmp.v)
 if rotate:v=np.column_stack((.5-v[:,2],v[:,1],v[:,0]))
 # Exact original source UVs and independent closed physical components; source panels reused as construction method only.
 start=0
 for part in tmp.parts:
  nv=part['vertices'];nf=part['triangles'];ix=sum(q['triangles']for q in tmp.parts[:start]) if start else 0
  offset=sum(q['vertices']for q in tmp.parts[:start])if start else 0
  target.part(part['name'],v[offset:offset+nv],np.asarray(tmp.f[ix:ix+nf])-offset,tmp.uv[ix:ix+nf],tmp.sm[ix:ix+nf]);start+=1
def plaster_leg(m,name,stage,y0,y1,front,back,step):
 length=.5-front;n=math.ceil(length/step)+1;x=np.linspace(0,1,n);y=np.linspace(y0,y1,math.ceil((y1-y0)/step)+1)
 xx,yy=np.meshgrid(x,y);p=np.column_stack((xx.ravel(),yy.ravel()));nom=p[:,0]*length
 u=(nom+2 if stage==0 else nom+front-.5)/2;uv=np.column_stack((u,p[:,1]/2))
 h=mapcoord(H,np.vstack(((1-uv[:,1])*H.shape[0]-.5,uv[:,0]*H.shape[1]-.5)),order=1,mode='grid-wrap')
 fade=np.clip(np.minimum(nom,length-nom)/.012,0,1);fade*=fade*(3-2*fade);d=front+np.sign(front-back)*.004*(h-.5)*fade
 def point(a,b,z):return (a*(.5-z),b,z)if stage==0 else(.5-z,b,z+a*(.5-z))
 v=[point(a,b,z)for(a,b),z in zip(p,d)];f=[];us=[];sm=[]
 for j in range(len(y)-1):
  for i in range(n-1):
   a=j*n+i;b=a+1;c=a+n+1;dd=a+n
   for t in [(a,b,c),(a,c,dd)]:f.append(t);us.append(uv[list(t)]);sm.append(1)
 ed={}
 for a,b,c in f:
  for i,j in [(a,b),(b,c),(c,a)]:
   k=tuple(sorted((i,j)))
   if k in ed:del ed[k]
   else:ed[k]=(i,j)
 rim=sorted({i for e in ed.values()for i in e});bk={i:len(v)+k for k,i in enumerate(rim)}
 for i in rim:v.append(point(p[i,0],p[i,1],back))
 center=len(v);v.append(point(.5,(y0+y1)/2,back));ts=[]
 for i,j in ed.values():ts.extend([(j,i,bk[i]),(j,bk[i],bk[j]),(bk[j],bk[i],center)])
 f+=ts;us+=uvproject(local(v,stage),ts,'y',tile=2);sm+=[0]*len(ts);m.part(name,v,f,us,sm)
core=Mesh('Core');sweep(core,'116mm_original_datum_closed_core',[(0.,.006),(3.,.006),(3.,.111),(0.,.111)],2,grain='y');sweep(core,'continuous_lower_backing',[(0.,.111),(1.020,.111),(1.020,.122),(0.,.122)],2,grain='y');write(core,'Core')
cap=[(.972,.112),(1.023,.112),(1.023,.158),(1.020,.166),(1.014,.174),(1.005,.176),(.999,.171),(.994,.163),(.987,.161),(.982,.154),(.972,.148)]
base=[(0,.120),(.090,.120),(.090,.155),(.085,.163),(.077,.166),(.068,.160),(.062,.154),(.008,.154),(0,.157)]
for tier,step in [('Near',.036),('Far',.10)]:
 m=Mesh('Plaster'+tier)
 for stage in [0,1]:
  plaster_leg(m,'actual_photogrammetry_outer_plaster_leg'+str(stage),stage,1.012,3,.150,.108,step)
  plaster_leg(m,'actual_photogrammetry_rear_plaster_leg'+str(stage),stage,0,3,0,.008,step)
 write(m,'Plaster'+tier)
 m=Mesh('Wood'+tier)
 # Distinct narrower physical field panels defining each leg at actual inside corner. Near/far use previous exact shaped panel method.
 for i,(lo,hi)in enumerate([(.038,.311),(.189,.462)]):
  t=Mesh('leg');panel(t,5+i,lo,hi,.145,.905,tier);attach(m,t,bool(i))
 # Exact existing modular half stile profile on both original mate planes.
 t=Mesh('in');extrude(t,'incoming_exact_half_stile',[(0,.12),(.038,.12),(.038,.146),(.035,.151),(0,.151)],.145,.905,'y','y',phase=(.692,.31));attach(m,t)
 t=Mesh('out');extrude(t,'outgoing_exact_half_stile',[(.462,.12),(.5,.12),(.5,.151),(.465,.151),(.462,.146)],.145,.905,'y','y',phase=(0,.31));attach(m,t,True)
 # Individually sculpted actual inside 90-degree miter column. Both field edges end against this physically backed L polygon.
 t=Mesh('miter');prof=[(.311,.120),(.380,.120),(.380,.189),(.354,.189),(.349,.186),(.349,.151),(.314,.151),(.311,.146)]
 # Extrude horizontal X/Z polygon through actual molded panel field height.
 extrude(t,'separate_inner_corner_miter_stile',prof,.145,.905,'y','y',phase=(.35,.31));attach(m,t)
 for nm,p,phase in [('physical_bottom_rail',[(.09,.120),(.145,.120),(.145,.146),(.141,.151),(.095,.151),(.09,.147)],(.22,.47)),('physical_top_rail',[(.905,.120),(.972,.120),(.972,.147),(.968,.151),(.910,.151),(.905,.146)],(.22,.47)),('true_wrapped_cap',cap,(.12,.31)),('true_wrapped_skirting',base,(.48,.13))]:sweep(m,nm,p,phase=phase)
 write(m,'Wood'+tier)
j={'asset':'A-CORNER-006 Brackenwell','scope':'Original distinct 0.5m reentrant 90-degree full-height wainscot return for exact Briarwell nominal .15m sockets. Actual full L mitered profile and real separate shoulder/contact geometry. Not real installation nor complete room.','incoming_start_x_m':0.,'outgoing_end_z_m':.5,'nominal_footprint_m':[.5,.5],'height_m':3.,'outgoing_old_wall_pos_local':[.5,0,.5],'outgoing_old_wall_ry_rad':-math.pi/2,'authentic_existing_height_sha256':sha(height),'prior_source_tool_sha256':sha(origin),'exact_source_datum':{'wall_front':.15,'wall_back':0.,'closed_backing_start_end':[.006,.111],'lower_board':[.111,.122],'cap_max':.176,'skirt_max':.166},'mitered_exact_prior_profiles':{'cap':cap,'base':base},'roles':roles,'visible_triangles':{t:sum(r['triangles']for k,r in roles.items()if k=='Core'or k.endswith(t))for t in ['Near','Far']}}
(N/'geometry.json').write_text(json.dumps(j,indent=2)+'\n');print('BRACKENWELL',j['visible_triangles'])
