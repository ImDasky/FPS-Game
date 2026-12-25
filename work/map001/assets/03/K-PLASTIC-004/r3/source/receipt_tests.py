"""Independent ray and triangle audit of the two real Godot-mesh readbacks, transfer of full baked rib normals, actual receiver seat and missing-support controls. Run in Blender for BVH."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
a=sys.argv[sys.argv.index('--')+1:];N,NR,P,source,E=map(Path,a[:5]);E.mkdir(exist_ok=True,parents=True)
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
r=json.loads((N/'native.json').read_text());r2=json.loads((NR/'native.json').read_text());host=json.loads((NR/'receive.json').read_text());assert r['pass'] and r2['pass'] and host['pass']
for name,pin in host['native_geometry_pins']:assert H(NR/name)==pin
def trees(v):
 data=[]
 for row in v:
  pts=np.array(row['p']);f=np.array(row['indices'])[:,[0,2,1]];norm=np.array(row['n']);t=BVHTree.FromPolygons(pts.tolist(),f.tolist(),all_triangles=True);data.append((t,pts,f,norm))
 return data
def hits(z,x,zz,top=.25):
 out=[]
 for k,(t,pts,f,norm) in enumerate(z):
  pos,n,ix,d=t.ray_cast(Vector((x,top,zz)),Vector((0,-1,0)),.56)
  if pos is not None:out.append((float(pos.y),int(k),int(ix)))
 return sorted(out,reverse=True)
def topo(v):
 # Count balanced edges after welding only identical textured seams. No source grouping assumed.
 lookup={};fcs=[];verts=[]
 for q in v:
  ix=[]
  for xyz in q['p']:
   p=tuple(round(e,8) for e in xyz)
   if p not in lookup:lookup[p]=len(verts);verts.append(xyz)
   ix.append(lookup[p])
  fcs.extend(np.array(ix)[np.array(q['indices'])[:,[0,2,1]]].tolist())
 F=np.array(fcs);V=np.array(verts);edges=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);tags=np.sort(edges,axis=1);uniq,inv,c=np.unique(tags,return_inverse=True,return_counts=True,axis=0)
 sign=np.where(edges[:,0]<edges[:,1],1,-1);imbal=np.bincount(inv,weights=sign);pp=V[F[:,0]];volume=(pp*np.cross(V[F[:,1]],V[F[:,2]])).sum()/6
 return {'unwelded_uv_seams_removed_for_topology_only':True,'welded_vertices':len(V),'true_faces':len(F),'edge_count':len(uniq),'not_two_adjacent_faces':int((c!=2).sum()),'directional_edge_balance_violations':int((imbal!=0).sum()),'volume_cm3':float(volume*1e6),'euler':len(V)-len(uniq)+len(F)}
nearj=json.loads((N/'near-native.json').read_text());farj=json.loads((N/'far-native.json').read_text());T=trees(nearj);tf=trees(farj);nt=topo(nearj);ft=topo(farj)
K=np.array(json.loads((source/'profile.json').read_text())['spline_x_height_derivative_mm'])
def prof(x):
 u=x%6;i=np.clip(np.searchsorted(K[:,0],u,side='right')-1,0,len(K)-2);b=K[i+1];a=K[i];span=b[...,0]-a[...,0];t=(u-a[...,0])/span;s=1-t
 h=(1+2*t)*s*s*a[...,1]+t*s*s*span*a[...,2]+t*t*(3-2*t)*b[...,1]+t*t*(t-1)*span*b[...,2]
 slope=6*t*s*(b[...,1]-a[...,1])/span+s*(1-3*t)*a[...,2]+t*(3*t-2)*b[...,2];return h,slope
normalfile=next(P.glob('*NormalGL_Far.png'));im=bpy.data.images.load(str(normalfile));im.colorspace_settings.name='Non-Color';width,height=im.size;d=np.empty(width*height*4,np.float32);im.pixels.foreach_get(d);A=d.reshape(height,width,4)[...,:3]
rng=np.random.default_rng(7290);u=rng.uniform(.0001,71.9999,2400);v=rng.uniform(.0001,143.9999,2400);expected,ds=prof(u);he=[];zero=[];err=[];flip=[]
for x,z,em,sl in zip(u,v,expected,ds):
 hit=hits(T,x/1000-.036,z/1000-.072,.016);hitf=hits(tf,x/1000-.036,z/1000-.072,.016);assert hit and hitf
 he.append(hit[0][0]*1000);zero.append(abs(hitf[0][0])*1000);nn=np.array([-sl,0,1.]);nn/=np.linalg.norm(nn)
 ix=int(x/72*width)%width;iy=int((1-z/48)*height)%height;normal=np.array(A[iy,ix])*2-1;normal/=np.linalg.norm(normal)
 err.append(np.degrees(np.arccos(np.clip(nn@normal,-1,1))));flip.append(np.degrees(np.arccos(np.clip((nn*np.array([-1,1,1]))@normal,-1,1))))
he=np.asarray(he);dE=np.abs(he-expected)*1000;zmax=float(max(zero));cx,cy,cz=host['placement_origin'];recv={};study=np.array([json.loads((NR/'strip65cm.json').read_text())[1]['p']])[0];heel=float(study[:,1].min())+cy
for lod in ('near','far'):
 q=trees(json.loads((NR/('receiver-'+lod+'.json')).read_text()));g=[];wrongz=[];wrongside=[];wrup=[]
 for x in np.linspace(cx-.036,cx+.036,15):
  for z in np.linspace(cz-.325,cz+.325,65):
   hit=hits(q,x,z);assert hit and hit[0][1]==1;g.append((heel-hit[0][0])*1000);wrup.append((heel+.004-hit[0][0])*1000)
   shifted=hits(q,x+.155,z);wrongside.append(int(not shifted or shifted[0][1]!=1))
 for x in np.linspace(cx-.035,cx+.035,49):
  hh=hits(q,x,-3.0);wrongz.append(999. if not hh else (heel-hh[0][0])*1000)
 recv[lod]={'true_contact_count':len(g),'true_limestone_only':True,'max_abs_seat_gap_mm':float(np.max(np.abs(g))),'wrong_lift_rejected_over_3p9mm':int(np.sum(np.array(wrup)>3.9)),'wrong_side_out_of_stone':sum(wrongside),'cross_joint_sample_count':len(wrongz),'wrong_transverse_joint_gaps_over_6mm':int(np.sum(np.array(wrongz)>6)),'transverse_gap_mm_range':[min(wrongz),max(wrongz)]}
pass0=bool(all(t['not_two_adjacent_faces']==0 and t['directional_edge_balance_violations']==0 and t['euler']==2 and t['volume_cm3']>0 for t in [nt,ft]) and np.max(dE)<6.5 and zmax<.002 and np.median(err)<np.median(flip) and all(gg['max_abs_seat_gap_mm']<.02 and gg['wrong_lift_rejected_over_3p9mm']==975 and gg['wrong_side_out_of_stone']==975 and gg['wrong_transverse_joint_gaps_over_6mm']==49 for gg in recv.values()))
rec={'asset':'K-PLASTIC-004','native':'canonical and nested native readbacks exact on original resources and actual meshes; independently audited', 'same_geometry_after_relocation': [u['sha']==v['sha'] for u,v in zip(r['native'],r2['native'])], 'same_all_decoded_field_files_after_relocation':[u['sha']==v['sha'] for u,v in zip(r['fields'],r2['fields'])],'near_topology':nt,'far_topology':ft,'near_profile_solid_rays':len(u),'true_height_error_um_p50_p95_max':np.percentile(dE,[50,95,100]).tolist(),'maximum_flat_geometric_height_mm':zmax,'source_far_normal_vs_true_macro_tangent_deg_p50_p95':np.percentile(err,[50,95]).tolist(),'opposite_x_tangent_control_deg_p50_p95':np.percentile(flip,[50,95]).tolist(),'matching_native_shopfront_receiver':recv,'actual_stone_material':host['actual_stone'],'native_image_performance':'native decoded RAM bytes only; no game FPS/GPU claim','pass':pass0}
(E/'native-independent-profile-and-fit.json').write_text(json.dumps(rec,indent=2)+'\n');print(rec)
