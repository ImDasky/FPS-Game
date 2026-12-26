"""A physically separate optional A-CEILING-002 x O-ILIGHT-006 geometric
fit trial. All roof solids are active, not just the allied circular lip. Neither
source is overwritten. Requires exact original receipts plus native Godot."""
import json,argparse,shutil,tempfile,subprocess,hashlib,os,itertools
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--roof',type=Path,required=True);p.add_argument('--lamp-dump',type=Path,required=True);p.add_argument('--study',type=Path,required=True)
p.add_argument('--replay-native',action='store_true',help='Only accepts the exact 10 already pinned cold-import arrays.');a=p.parse_args();q=Path(__file__).resolve().parents[1];a.study.mkdir(exist_ok=True,parents=True);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rr=a.roof/'checks/source-first-ceiling-solid.json';assert h(rr)=='ec554e7fa2e4a3efea20025d2184c28ff06a1d1ec5dfe0a6ef5e079a30a70781';assert h(a.lamp_dump)=='ebbb2a9780b3aa62f7a9bad1627fb6a911a6e26d98c9eb8cfb2acdc6e167ad61'
donors=[d for d in json.loads(rr.read_text())['files']if d['path'].endswith('.obj')];assert len(donors)==10
for d in donors:assert h(a.roof/d['path'])==d['sha256']
if a.replay_native:
 assert h(a.study/'native-ceiling.json')=='337614a06f04e03f30e92579d93a49e1593c205d6e0e74d519b8c3ab85d06f36'
else:
 with tempfile.TemporaryDirectory() as t:
  tmp=Path(t);dst=tmp/'article/ceiling';dst.mkdir(parents=True)
  for d in donors:shutil.copyfile(a.roof/d['path'],dst/Path(d['path']).name)
  (tmp/'project.godot').write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n');shutil.copyfile(q/'source/read_ceiling.gd',tmp/'read.gd')
  env=os.environ|{'ACTUAL_CEILING':'res://article/ceiling','ACTUAL_CEILING_JSON':str(a.study.resolve()/'native-ceiling.json')}
  for k in ['CACHE','DATA','CONFIG','RUNTIME']:
   dr=tmp/('run-'+k);dr.mkdir();env['XDG_'+k+('_DIR'if k=='RUNTIME'else'_HOME')]=str(dr)
  for cmd in [['--editor','--import'],['--quit-after','90','--script','res://read.gd']]:
   r=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(tmp),*cmd],env=env,capture_output=True,text=True,timeout=90)
   if r.returncode or 'ERROR:' in r.stdout+r.stderr:raise RuntimeError((r.stdout+r.stderr)[-2500:])
ceiling=json.loads((a.study/'native-ceiling.json').read_text());lamp=json.loads(a.lamp_dump.read_text());ld={};cd={}
def shape(part,shift):
 v=np.array(part['v'])-np.asarray(shift)[None,:];fac=np.array(part['ix']).reshape(-1,3);return v[fac]
for t in ['near','far']:
 ld[t]=[shape(x,[0,0,0])for x in lamp[t].values()]
 cd[t]=[np.concatenate([shape(s,[2.,0,2.]) for s in part['surfaces']])for part in ceiling[t]]
def radial(geom,theta):
 v=geom.reshape(-1,3);axs=np.array([np.cos(theta),0,np.sin(theta)]);perp=axs[[2,1,0]]*np.array([1,0,-1]);height=geom[:,:,1];s=(v@perp).reshape((-1,3));t=(s.min(axis=1)<0)&(s.max(axis=1)>0);s=s[t];tri=geom[t];lines=[]
 for idx,vals in enumerate(s):
  vs=tri[idx];cuts=[]
  for i,j in [(0,1),(1,2),(2,0)]:
   if vals[i]*vals[j]<0:
    w=vals[i]/(vals[i]-vals[j]);xyz=vs[i]*(1-w)+vs[j]*w;cuts.append([xyz@axs,xyz[1]])
  if len(cuts)==2 and min(x[0]for x in cuts)>-.000001:lines.append(cuts)
 return np.array(lines).reshape((-1,2,2))
def reach(lines,z,outer):
 default=-100. if outer else 100.;res=np.full(z.shape,default)
 for (r0,y0),(r1,y1) in lines:
  mask=(z>min(y0,y1))&(z<max(y0,y1))
  if mask.any():
   x=r0+(r1-r0)*(z[mask]-y0)/(y1-y0)
   res[mask]=np.maximum(res[mask],x)if outer else np.minimum(res[mask],x)
 return res
def underside(tri,points,heights,highest):
 # Barycentric vertical intersections directly in SI xz plane; no unsupported
 # near-zero axis projection. Return first lower/upper point on actual geometry.
 ax=tri[:,0,0];az=tri[:,0,2];e=tri[:,1]-tri[:,0];f=tri[:,2]-tri[:,0];den=e[:,0]*f[:,2]-e[:,2]*f[:,0];good=np.abs(den)>1e-14;den=den[good];e=e[good];f=f[good];ax=ax[good];az=az[good];yy=tri[good,0,1];out=[]
 for px,pz in points:
  x=px-ax;z=pz-az;u=(x*f[:,2]-z*f[:,0])/den;v=(e[:,0]*z-e[:,2]*x)/den;hit=(u>=-2e-8)&(v>=-2e-8)&(u+v<=1.00000002);ys=yy[hit]+u[hit]*e[hit,1]+v[hit]*f[hit,1];ys=ys[(ys>=heights[0])&(ys<=heights[1])];out.append((ys.max()if highest else ys.min())if ys.size else np.nan)
 return np.array(out)
zs=np.arange(.000013,.063,.00005);th=.011+np.arange(31)*np.pi*2/31;radials={};points=np.array([[np.cos(k)*v,np.sin(k)*v]for k in th for v in [.062,.0635,.065,.06625]])
for t in ['near','far']:
 radials['lamp',t]=np.stack([reach(np.concatenate([radial(g,k)for g in ld[t]]),zs,True)for k in th])
 radials['ceiling',t]=np.stack([reach(np.concatenate([radial(g,k)for g in cd[t]]),zs,False)for k in th])
def geometry_receipt(t,u):
 left=radials['lamp',t];right=radials['ceiling',u];assert (left>.019).all() and (right<.15).all();clearance=(right-left)*1000
 # At each ray, the annular seal's top and actual ceiling's room face should
 # meet. A wrongly pulled-down light creates a genuine 4mm gap.
 A=underside(ld[t][2],points,[-.01,.001],True);B=underside(np.concatenate(cd[u]),points,[-.001,.001],False);assert np.isfinite(A+B).all(),(t,u,int(np.isnan(A).sum()),int(np.isnan(B).sum()))
 fringe=[.06125,.06825];fp=np.array([[np.cos(k)*v,np.sin(k)*v]for k in th for v in fringe])
 # An additional original exploratory station near the seal's outer geometric
 # limit is deliberately retained. A faceted outer ring need not exist at every
 # such point. Report fixture-vs-receiver misses separately instead of calling
 # an unoccupied local radius an installed gap.
 edge_a=underside(ld[t][2],fp,[-.01,.001],True);edge_b=underside(np.concatenate(cd[u]),fp,[-.001,.001],False)
 gap=(B-A)*1000;wrong_g=(B-(A-.004))*1000
 # Section at theta[0]. Shift lamp 8mm towards +theta[0]; this keeps that
 # section *exactly* coplanar. No fake scalar translation applied elsewhere.
 bad=(right[0]-left[0]-.008)*1000
 print(t,u,clearance.min(),clearance.max(),np.abs(gap).max(),bad.min(),(bad<0).sum(),flush=True)
 assert clearance.min()>2.25 and clearance.max()>20 and np.abs(gap).max()<.003 and wrong_g.min()>3.998 and bad.min()<-4 and (bad<0).sum()>250
 return {'fixture_tier':t,'ceiling_tier':u,'angular_sections':len(th),'heights_per_section':len(zs),'clearance_mm_min_max':[float(clearance.min()),float(clearance.max())],'seat_contacts':len(gap),'outer_and_inner_margin_samples':len(fp),'margin_points_no_actual_fixture_ring':int((~np.isfinite(edge_a)).sum()),'margin_points_no_receiving_soffit':int((~np.isfinite(edge_b)).sum()),'worst_seat_gap_mm':float(np.abs(gap).max()),'wrong_lowered_4mm_min_gap_mm':float(wrong_g.min()),'wrong_8mm_translated_positive_intrusion_mm':float(-bad.min()),'wrong_8mm_interfering_height_samples':int((bad<0).sum())}
out={'asset':'O-ILIGHT-006 R2 + first solid A-CEILING-002 R1','source_ceiling_receipt_sha256':h(rr),'source_frozen_lamp_native_dump':h(a.lamp_dump),'actual_Godot_ceiling_dump':h(a.study/'native-ceiling.json'),'actual_imported_ceiling_triangles_near_far':ceiling['total_triangles'],'checks':[geometry_receipt(t,u)for t,u in itertools.product(['near','far'],repeat=2)],'scope':'Detached fit of the unchanged original functional decorative lamp/recovered geometry and a distinct 4×4m authored roof, using all actual independent native vertices incl backed soffit. This is not an in-game graphics, hardware lighting, illumination/product, system-level performance, or all-room placement test.'}
(q/'evidence/actual-receiver-fit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['checks'],indent=1))
