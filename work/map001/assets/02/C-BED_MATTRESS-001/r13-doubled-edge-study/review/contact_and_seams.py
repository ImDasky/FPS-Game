"""Read the emitted OBJ triangles as physical objects; independent evaluator, no call to the producer geometry source. Units millimetres."""
from pathlib import Path
import collections,json,sys,math
import numpy as np
r=Path(sys.argv[1]);d=r/'production/Map001/Props/C-BED_MATTRESS-001/meshes'
def obj(p):
 vs=[];ff={};nm=None
 for ln in p.open():
  if ln.startswith('v '):vs.append([float(x)*1000 for x in ln.split()[1:]])
  elif ln.startswith('# component '):nm=ln[12:].strip();ff[nm]=[]
  elif ln.startswith('f '):ff[nm].append([int(x.split('/')[0])-1 for x in ln.split()[1:]])
 v=np.array(vs);return {nm:v[np.asarray(f)]for nm,f in ff.items()}
class Layer:
 def __init__(self,t):
  self.t=t;self.mi=t.min(axis=1);self.ma=t.max(axis=1)
 def hit(self,axes,a,b):
  ia,ib,ic=axes;i=(self.mi[:,ia]<=a+1.e-5)&(self.ma[:,ia]>=a-1.e-5)&(self.mi[:,ib]<=b+1.e-5)&(self.ma[:,ib]>=b-1.e-5);t=self.t[i]
  if not len(t):return []
  A=t[:,0];B=t[:,1]-A;C=t[:,2]-A;q1=a-A[:,ia];q2=b-A[:,ib];det=B[:,ia]*C[:,ib]-B[:,ib]*C[:,ia];use=abs(det)>1.e-9;den=np.where(use,det,1);s=(q1*C[:,ib]-q2*C[:,ia])/den;u=(B[:,ia]*q2-B[:,ib]*q1)/den;vals=np.sort((A[:,ic]+s*B[:,ic]+u*C[:,ic])[use&(s>=-1.e-7)&(u>=-1.e-7)&(u+s<=1.0000001)])
  return vals[np.r_[True,np.diff(vals)>1.e-4]].tolist()if len(vals)else []
 def vertical(self,x,z):return self.hit((0,2,1),x,z)
def rng(l):return np.round([min(l),max(l)],4).tolist()if l else []
def test(level):
 g={}
 for a in d.glob('*_'+level+'.obj'):
  g.update({nm:Layer(v)for nm,v in obj(a).items()})
 assert len(g)==36;bed=g['single_ticking_resilient_mattress_body'];blank=g['halfturned_woven_cover_with_foot_drop'];pil=g['linen_pillow_real_soft_envelope'];feet=[];frame_on_foot=[];slats=[];matt_support=[];pillow=[];throw=[];blank_thick=[];seams=[];corners=[];headers=[];negative=[]
 for i,(x,z)in enumerate([(w,q)for q in [-970.,970.]for w in [-472.,472.]],1):
  shoe=g['replaceable_dark_felt_floor_pad_'+str(i)];leg=g[('head'if z<0 else'foot')+'_stile_'+str(i)]
  for angle in np.arange(15)*math.tau/15+.071:
   xx=x+8*math.cos(angle);zz=z+8*math.sin(angle);a=shoe.vertical(xx,zz);b=leg.vertical(xx,zz);assert len(a)==2 and len(b)==2;feet.append(a[0]);frame_on_foot.append(b[0]-a[-1])
 for j,z in enumerate(np.linspace(-891.,891.,13)):
  for xi,sign in enumerate([-1,1]):
   for off in [-18.,0.,18.]:
    x=sign*445.;a=g['inner_slat_cleat_'+str(xi)].vertical(x,z+off);b=g['inset_birch_slat_'+str(j+1)].vertical(x,z+off);c=bed.vertical(x*.78,z+off);b2=g['inset_birch_slat_'+str(j+1)].vertical(x*.78,z+off);assert len(a)==2 and len(b)==2 and len(c)>=2 and len(b2)==2
    slats.append(b[0]-a[-1]);matt_support.append(c[0]-b2[-1])
 for x in np.linspace(-137,137,9):
  for z in np.linspace(-704,-576,6):
   pp=pil.vertical(x,z);bb=bed.vertical(x,z);assert len(pp)==2 and len(bb)>=2;pillow.append(pp[0]-bb[-1])
 for x in [-317.,-240.,-155.,-53.,27.,115.,205.,307.]:
  for z in [285.,342.,407.,480.,551.]:
   q=blank.vertical(x,z);b=bed.vertical(x,z);assert len(q)==2 and len(b)>=2;throw.append(q[0]-b[-1]);blank_thick.append(q[-1]-q[0])
 for z in np.linspace(-800,800,29):
  for nm,y in [('upper_sewn_mattress_piping',442.),('lower_sewn_mattress_piping',284.3)]:
   a=g[nm].hit((1,2,0),y,z);w=bed.hit((1,2,0),y,z);assert len(a)>=4 and len(w)>=2;right=[i for i in a if i>0];left=[i for i in a if i<0]
   # Signed exposed reach above true side: positive means piping protrudes, while the other side of cord sits in the seam.
   seams.append((right[-1]-w[-1],w[-1]-right[0],w[0]-left[0],left[-1]-w[0]))
 for z in [400.,530.,710.,830.]:
  # At these vertical stations each right-hand hanging panel should clear the pillow/mattress side where it is exposed.
  for y in [410.,419.,428.,437.]:
   b=bed.hit((1,2,0),y,z);h=blank.hit((1,2,0),y,z)
   if b and h and max(h)>0:corners.append(min(q for q in h if q>0)-max(b))
 # Separate two layered back boards and an open reveal; probes in front/back direction at the left and right chair-side heights.
 for x in np.linspace(-400.,400.,13):
  ran=[]
  for y in np.linspace(560.,810,501):
   a=g['fitted_sprung_ash_crest_0'].hit((0,1,2),x,y);b=g['fitted_sprung_ash_crest_1'].hit((0,1,2),x,y)
   ran.append((y,bool(a),bool(b)))
  t=max(v[0]for v in ran if v[1]);b=min(v[0]for v in ran if v[2]);headers.append(b-t)
  mid=(b+t)*.5;assert not g['fitted_sprung_ash_crest_0'].hit((0,1,2),x,mid)and not g['fitted_sprung_ash_crest_1'].hit((0,1,2),x,mid);negative.append(mid)
 checks={'sixty_ground_witnesses':len(feet)==60 and max(abs(i)for i in feet)<.02,'sixty_real_pad_wood_seats':max(abs(i)for i in frame_on_foot)<.03,'78_slat_cleat_contact_sites':len(slats)==78 and max(abs(v)for v in slats)<.08,'78_slat_mattress_contacts':len(matt_support)==78 and max(abs(v)for v in matt_support)<.08,'pillow_rest_patch_within_1mm':len(pillow)==54 and min(pillow)>-1. and max(pillow)<1.,'blanket_upper_broad_area_not_submerged':min(throw)>-1.2,'real_throw_thickness':min(blank_thick)>1.5 and max(blank_thick)<4.5,'both_raised_and_seated_piping':all(min(s)>.05 for s in seams),'free_side_hang':len(corners)>=8 and min(corners)>-.75,'actual_headboard_reveal':len(headers)==13 and min(headers)>10 and max(headers)<45,'6mm_moved_base_rejected':min(feet)+6>5.9,'fabric_6mm_below_mattress_rejected':max(pillow)-6<-4.8}
 return {'pass':all(checks.values()),'checks':{k:bool(v)for k,v in checks.items()},'feet_y_mm':rng(feet),'wood_above_pad_mm':rng(frame_on_foot),'slat_minus_cleat_mm':rng(slats),'mattress_minus_slat_mm':rng(matt_support),'pillow_skin_minus_mattress_mm':rng(pillow),'throw_lower_minus_mattress_mm':rng(throw),'sampled_throw_vertical_thickness_mm':rng(blank_thick),'seam_hand_signed_mm':np.round([np.array(seams).min(0),np.array(seams).max(0)],5).tolist(),'hanging_side_clearance_mm':rng(corners),'headboard_open_reveal_mm':rng(headers),'units':'mm, read first actual triangle intersections, not matching parameter heights'}
j={'scope':'Measured physical fit of original actually exported OBJ triangles in both tiers. Lower sheet may compress slightly; tests make clear where revision remains. Not a full art or real-world load review.','tiers':{l:test(l)for l in ['Near','Far']}};j['pass']=all(t['pass']for t in j['tiers'].values());(r/'proof/source-native-contact.json').write_text(json.dumps(j,indent=2)+'\n')
for l,t in j['tiers'].items():print(l,t['pass'],[k for k,v in t['checks'].items()if not v],{k:v for k,v in t.items()if k.endswith('_mm')})
