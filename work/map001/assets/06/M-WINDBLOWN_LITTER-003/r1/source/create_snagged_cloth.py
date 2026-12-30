"""Original snagged decorative cloth with authored closed geometry poses, no wind/physics/gameplay or hazardous process."""
from pathlib import Path
import json,hashlib,numpy as np
from collections import Counter
from PIL import Image,ImageDraw
r=Path(__file__).resolve().parents[1]
NX,NY=9,8;n=NX*NY;uv=np.array([[i/(NX-1),1-j/(NY-1)]for j in range(NY)for i in range(NX)]*2)
def poses(mode):
 out=[]
 end=[.205,.224,.217,.235,.218,.231,.212,.198]
 for j,t in enumerate(np.linspace(0,1,NY)):
  y0=-.089+.164*t
  for i,u in enumerate(np.linspace(0,1,NX)):
   # Intentionally fixed snag edge, physically irregular torn free hem and soft fold.
   x=-.005+u*end[j]+.0022*np.sin(7*t+3*u)*u
   y=y0+.0036*np.sin(11*t+4*u)*u**1.7+.0060*u*u*np.sin(5.2*t)
   z=.010*u+.012*np.sin(2.2*np.pi*u+.6*t)*u+.013*u*u*(.58+.42*np.cos(2*np.pi*t))
   z=max(0.,z)
   if mode==1:
    z+=.029*u*u*(.63+.37*np.sin(np.pi*t+.4));x-=.010*u*u;y+=.008*u*u*np.sin(np.pi*t)
   if mode==2:
    z+=.007*u*u*(.35+.65*np.cos(2.7*t+.4));x+=.006*u*u;y-=.012*u*u*(.72+.28*np.cos(np.pi*t))
   out.append([x,y,z])
 V=np.asarray(out,float);assert V[:,2].min()>=0
 return np.vstack([V,V-[0,0,.00085]])
F=[]
for j in range(NY-1):
 for i in range(NX-1):
  a=j*NX+i;b=a+1;c=a+NX;d=c+1
  for f in [(a,b,d),(a,d,c)] if(i+j)%2==0 else [(a,b,c),(b,d,c)]:
   F.extend([('front',f),('reverse',(f[2]+n,f[1]+n,f[0]+n))])
B=list(range(NX))+[j*NX+NX-1 for j in range(1,NY)]+list(range(n-2,n-NX-1,-1))+[j*NX for j in range(NY-2,0,-1)]
for a,b in zip(B,B[1:]+B[:1]):F.extend([('edge',(b,a,a+n)),('edge',(b,a+n,b+n))])
E=Counter(tuple(sorted((f[i],f[(i+1)%3])))for k,f in F for i in range(3));assert set(E.values())=={2}
def emit(V):
 normals=np.zeros_like(V)
 for k,f in F:
  a,b,c=V[list(f)];N=np.cross(b-a,c-a)
  if k!='edge':
   for i in f:normals[i]+=N
 vv=[];nn=[];uu=[]
 for k,f in F:
  a,b,c=V[list(f)];N=np.cross(b-a,c-a);N/=np.linalg.norm(N)
  # Godot native clockwise winding, explicit outward normals.
  for i in(f[0],f[2],f[1]):
   vv.append(list(V[i]));nn.append(list(N if k=='edge' else normals[i]/np.linalg.norm(normals[i])));uu.append(list(uv[i]))
 vol=sum(np.dot(V[a],np.cross(V[b],V[c]))/6 for _,(a,b,c) in F);assert vol>0
 return {'vertices':vv,'normals':nn,'uv':uu,'source_closed_volume_m3':float(vol)}
base=poses(0);A=poses(1);B2=poses(2)
# Both art targets exactly preserve every fixed anchored edge vertex.
fixed=[i for j in range(NY)for i in (j*NX,j*NX+n)]
assert np.array_equal(base[fixed],A[fixed]) and np.array_equal(base[fixed],B2[fixed])
shapes=[emit(x)for x in [base,A,B2]]
for i,(name,V) in enumerate(zip(['Base','Lift','Twist'],[base,A,B2])):
 o=r/'production'/f'SM_URB_BellmarshSnaggedCloth_{name}_003.obj'
 o.write_text('# Original editable closed torn cloth pose in meters\n'+'\n'.join('v %.9f %.9f %.9f'%tuple(x)for x in V)+'\n'+'\n'.join('vt %.9f %.9f'%tuple(u)for u in uv)+'\n'+'\n'.join('f '+' '.join(f'{j+1}/{j+1}'for j in f)for k,f in F)+'\n')
reg={'asset':'M-WINDBLOWN_LITTER-003','name':'Bellmarsh snagged faded cloth','revision':'R1','scope':'Purely decorative fictional single snagged cloth fragment with smooth hand-authored shape blend and local one-shot. Anchored relative to exact original inert stair rear guard/post, no actual wind, physical cloth simulation, heat, light, equipment, ignition, gameplay, collision or audio.','actual_receiver_scene':'PF_MarwickEnclosedStairwellFixture_001.tscn','inert_receiver_mesh_path':'Stair/Visual/Rail','registered_art_anchor_world_m':[1.25,2.12,-3.426],'registered_actual_visual_post_ray_xy_m':[1.25,2.12],'expected_original_inert_post_front_z_m':-3.432,'duration_s':6.4,'base_shape_closed_triangles':len(F),'actual_original_source_scope':'Optional original stair fixture, open lower void, not full enclosed or gameplay movement test.'}
(r/'production/art_profile.json').write_text(json.dumps(reg,indent=2)+'\n')
(r/'production/cloth_shapes.json').write_text(json.dumps({'poses':shapes},separators=(',',':'))+'\n')
(r/'production/BellmarshData.gd').write_text('extends RefCounted\nconst PROFILE='+json.dumps(reg,separators=(',',':'))+'\nconst SHAPES='+json.dumps(shapes,separators=(',',':'))+'\n')
# Original old canvas utility fabric, original muted blue woven stripe and tiny directional thread relief.
T=256;y,x=np.mgrid[0:T,0:T];u=x/(T-1);v=y/(T-1)
edge=np.maximum(0,(np.maximum(abs(2*u-1),abs(2*v-1))-.83)/.17)
warp=np.cos(2*np.pi*x/4.0);weft=np.cos(2*np.pi*y/4.0)
weave=.8*warp*weft+1.8*(warp+weft)*.5
soft=2.2*np.sin(2*np.pi*(.6*u+.24*v))+2.5*np.cos(2*np.pi*(.12*u+.74*v))
texture_base=np.array([151.,145.,128.])[None,None,:]+(weave+soft)[:,:,None]-edge[:,:,None]*np.array([10.,9.,7.])
# Faded woven service stripe, not printed pattern. Subtle edge irregularity and woven color interpolation.
stripe=np.exp(-((u-.60+.008*np.sin(20*v))/.045)**6)
stripe2=np.exp(-((u-.70+.005*np.cos(25*v))/.017)**4)
mix=np.minimum(1.,.78*stripe+.67*stripe2)
blue=np.array([81.,104.,112.])[None,None,:]+(weave+soft)[:,:,None]
rgb=texture_base*(1-mix[:,:,None])+blue*mix[:,:,None]
Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB').save(r/'production/cloth_albedo.png')
rough=np.uint8(np.clip(229+2.6*warp*weft+8*edge-8*stripe,0,255));Image.fromarray(rough,'L').save(r/'production/cloth_roughness.png')
o={'scope':'Actual original source closed geometry with fixed anchor, shared topology, two authored morph target forms and original material maps. No physical simulation.','vertices':len(base),'triangles':len(F),'edges_each_two_faces':len(E),'fixed_source_anchored_vertices':len(fixed),'actual_fixed_edge_pose_exact':True,'pose_source_dimensions_m':[(x.max(0)-x.min(0)).tolist()for x in [base,A,B2]],'material_maps':{}}
for p in r.glob('production/*.png'):o['material_maps'][p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'resolution':Image.open(p).size}
(r/'evidence/editable-shape-topology.json').write_text(json.dumps(o,indent=2)+'\n')
