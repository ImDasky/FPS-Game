"""Reusable compact original-source hull packer. Deterministic physical placement by exact imported Near/Far projected hulls. No new geometry or original source modification."""
from pathlib import Path
import os,json,hashlib,numpy as np,math
from scipy.spatial import ConvexHull
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';scratch=Path(os.environ['RAPID_ASSEMBLY_SCRATCH']);spec=json.loads((P/'author/assembly-brief.json').read_text());pins=json.loads((P/'author/source-pins.json').read_text());native0=(scratch/'actual-native-original-hulls.json').read_bytes();host=json.loads((scratch/'native-host.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(native0)==host['original_hulls_raw_sha256'];native=json.loads(native0);assert not native['failures'] and len(native['sources'])==9
# Positive yaw follows Godot Basis(Vector3.UP, theta): x->-Z.
def rotate(yaw):
 a=math.radians(yaw);return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
def hull2(v):
 v=np.unique(np.asarray(v),axis=0);return v[ConvexHull(v).vertices]
def hull(t):return hull2(np.asarray(t['actual_native_plan_hull_m']))
def axes(a,b):
 q=np.concatenate([np.roll(x,-1,axis=0)-x for x in [a,b]]);q=q[np.linalg.norm(q,axis=1)>1e-12];q=q/np.linalg.norm(q,axis=1)[:,None];return np.c_[-q[:,1],q[:,0]]
def sat(a,b):
 n=axes(a,b);x=a@n.T;y=b@n.T;return float(np.maximum(x.min(0)-y.max(0),y.min(0)-x.max(0)).max())
def pack(spec):
 names=spec['source_names'];gap=spec['minimum_union_gap_m'];items=[];prior=[]
 for name,yaw,d0 in zip(names,spec['yaw_deg'],spec['placement_directions']):
  a=native['sources'][name];rot=rotate(yaw);hs={tier:hull(t)@rot.T for tier,t in a['tiers'].items()};union=hull2(np.concatenate(list(hs.values())));center=union.mean(0);cur=union-center
  if not prior:t=np.zeros(2)
  else:
   d=np.asarray(d0,dtype=float);d/=np.linalg.norm(d);upper=max(float(np.max(k@d)-np.min(cur@d))for k in prior)+gap+.003;assert upper>0
   def separation(distance):return min(sat(k,cur+d*distance)for k in prior)
   assert separation(upper)>=gap-1e-10 and separation(0)<gap
   hi=upper;lo=max(0,hi-.001)
   while separation(lo)>=gap:
    hi=lo;lo=max(0,hi-.001);assert hi>0
   for _ in range(35):
    mid=(lo+hi)*.5
    if separation(mid)>=gap:hi=mid
    else:lo=mid
   t=d*hi
  tr=t-center;placed=union+tr;prior.append(placed);items.append({'name':name,'asset_id':a['asset_id'],'scene':pins['original_component_scenes'][name],'yaw_deg':float(yaw),'position_xz':tr,'union':placed,'tier_hulls':{k:v+tr for k,v in hs.items()}})
 allp=np.concatenate(prior);width=np.ptp(allp,axis=0)
 if width[0]>width[1]:
  # Rotate entire composition, retaining every relative angle/spacing so the narrow axis fits existing grade.
  R=rotate(90.)
  for item in items:
   item['yaw_deg']+=90.;item['position_xz']=item['position_xz']@R.T;item['union']=item['union']@R.T;item['tier_hulls']={k:v@R.T for k,v in item['tier_hulls'].items()}
 allp=np.concatenate([i['union']for i in items]);offset=(allp.min(0)+allp.max(0))*.5
 for item in items:
  item['position_xz']-=offset;item['union']-=offset;item['tier_hulls']={k:v-offset for k,v in item['tier_hulls'].items()}
 points=np.concatenate([i['union']for i in items]);width=np.ptp(points,axis=0);assert width[0]<.78 and width[1]<1.15,(spec['asset_id'],width)
 pairs={}
 for i,a in enumerate(items):
  for b in items[i+1:]:
   k=a['name']+'__'+b['name'];pairs[k]={'actual_union_hull_sep_lower_bound_mm':sat(a['union'],b['union'])*1000.,'mixed_tier_sep_lower_bound_mm':{t1+'/'+t2:sat(t1h,t2h)*1000. for t1,t1h in a['tier_hulls'].items()for t2,t2h in b['tier_hulls'].items()}}
   assert pairs[k]['actual_union_hull_sep_lower_bound_mm']>=gap*1000.-.001,(k,pairs[k])
 # Source component count distinct, and every component has a close prior/other neighbor.
 for a in items:assert min(sat(a['union'],b['union'])for b in items if b is not a)<.022
 comp=[]
 for i in items:
  x,z=i['position_xz'];comp.append({'name':i['name'],'asset_id':i['asset_id'],'source_scene':i['scene'],'local_position_m':[float(x),0.,float(z)],'yaw_deg':i['yaw_deg'],'scale':[1,1,1]})
 return {'asset_id':spec['asset_id'],'name':spec['name'],'status':'VALIDATING_DRAFT_WHOLE_ART_AND_DEPENDENCIES_HELD','distinct_use':spec['distinct_use'],'receiver_pivot_m':spec['receiver_pivot_m'],'components':comp,'actual_source_plan_width_depth_m':width.tolist(),'predicted_actual_source_convex_hull_gaps':pairs,'original_source_geometry_edited':False,'new_source_mesh_bytes':0,'new_texture_bytes':0,'new_collision_bytes':0,'baseline_candidate_only':True}
layouts=[]
for recipe in spec['recipes']:
 q=pack(recipe);aid=q['asset_id'];p=assets/'04'/aid/'r1-family-draft';prod=p/'production';author=p/'author';prod.mkdir(parents=True,exist_ok=True);author.mkdir(exist_ok=True)
 (author/'layout.json').write_text(json.dumps(q,indent=2)+'\n');sc=prod/(aid+'.tscn');text=[f'[gd_scene load_steps={len(q["components"])+1} format=3]',''];
 for i,r in enumerate(q['components'],1):
  canonical=Path(r['source_scene'])
  # Compute relative path from canonical repo location without copying underlying original files.
  base='work/map001/assets/04/'+aid+'/r1-family-draft/production';relative=os.path.relpath(canonical,base);text.append(f'[ext_resource type="PackedScene" path="{relative}" id="{i}"]')
 text+=['',f'[node name="{q["name"].replace(" ","_")}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/revision = "R1 family draft native source assembly; all original component art and integration states held"','metadata/baseline_candidate_only = true','metadata/integrated = false','metadata/use = "Original static nonblocking mixed discarded litter / material offcut arrangement. Existing source PackedScenes reused; no collider or live placement. Test on level grade only."']
 for i,r in enumerate(q['components'],1):
  a=math.radians(r['yaw_deg']);c=math.cos(a);s=math.sin(a);x,y,z=r['local_position_m'];vals=[c,0,s,0,1,0,-s,0,c,x,y,z];text+=['',f'[node name="{r["name"]}" parent="." instance=ExtResource("{i}")]',f'transform = Transform3D({", ".join(f"{v:.9f}"for v in vals)})']
 sc.write_text('\n'.join(text)+'\n');q['actual_new_scene_sha256']=sha(sc.read_bytes());q['canonical_scene_path']=f'work/map001/assets/04/{aid}/r1-family-draft/production/{aid}.tscn';layouts.append(q);print(aid,q['actual_source_plan_width_depth_m'],{k:round(v['actual_union_hull_sep_lower_bound_mm'],2)for k,v in q['predicted_actual_source_convex_hull_gaps'].items()},flush=True)
(P/'proof/layout-summary.json').write_text(json.dumps({'source_native_hull_export_sha256':sha(native0),'assets':layouts,'scope':'Editable real native source PackedScene arrangements with only transforms. Exact original Near/Far union hull compact placement; actual assembled scene independent validation separate.'},indent=2)+'\n')
