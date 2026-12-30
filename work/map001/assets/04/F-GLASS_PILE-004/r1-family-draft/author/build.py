"""Original narrow swept window debris native draft. Reuse actual 5 individual Harthfen geometric shard pairs (no mesh/material copies); derive deliberate new longitudinal packing from their original real indexed OBJ geometry."""
from pathlib import Path
import json,os,math,hashlib,numpy as np
from scipy.spatial import ConvexHull
P=Path(__file__).resolve().parents[1];spec=json.loads((P/'author/source-pins.json').read_text());local=json.loads(Path(os.environ['GLASS_LOCAL_MAP']).read_text());orig=Path(spec['source_original_scene']).parent;aid='F-GLASS_PILE-004';canonical=f'work/map001/assets/04/{aid}/r1-family-draft/production'
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={x['repository_destination']:x for x in spec['source_body_pins']}
def native_original_vertices(path):
 b=Path(local[str(path)]).read_bytes();p=pins[str(path)];assert len(b)==p['bytes']and sha(b)==p['sha256'] and p['exact'];return np.array([list(map(float,s.split()[1:4]))for s in b.decode().splitlines()if s.startswith('v ')])
def hull(v):
 v=np.unique(v,axis=0);return v[ConvexHull(v).vertices]
def rot(a):a=math.radians(a);return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
# Five distinct actual pieces form a compact linear swept strip rather than seven original widely scattered mixed-tint shards. Exact original scales and thickness.
names=spec['source_selected_shards'];recipe=[];ranges=[]
for i,(name,bias)in enumerate(zip(names,[8.,-13.,11.,-9.,17.])):
 pair={t:native_original_vertices(orig/'meshes'/f'{t}_{name}.obj')for t in ['Near','Far']}
 h=hull(np.concatenate([x[:,[0,2]]for x in pair.values()]));_,eig=np.linalg.eigh(np.cov(h.T));u=eig[:,-1];a=math.degrees(math.atan2(u[1],u[0]))-90.+bias;R=rot(a);hs={t:hull(v[:,[0,2]])@R.T for t,v in pair.items()};union=hull(np.concatenate(list(hs.values())));lo,hi=union.min(0),union.max(0)
 # Offset along longitudinal z by exact bounding boxes of both tiers; guaranteed true plan separation, with slight lateral stagger.
 gap=.0035+(.0011 if i%2 else 0.);z=0. if not ranges else ranges[-1][1]+gap;tr=np.array([(-1)**i*(.004+.0006*i)-(lo[0]+hi[0])*.5,z-lo[1]])
 ranges.append([z,z+hi[1]-lo[1]]);recipe.append({'name':name,'yaw_deg':a,'translate_xz_m':tr.tolist(),'original_mesh_paths':{t:str(orig/'meshes'/f'{t}_{name}.obj')for t in pair},'original_material_paths':{'Near':str(orig/'materials'/f'{name}_Near.tres'),'Far':str(orig/'materials'/('green_Far.tres' if name=='PaleChip'else 'clear_Far.tres'))},'original_obj_body_sha':{t:pins[str(orig/'meshes'/f'{t}_{name}.obj')]['sha256']for t in pair},'_hulls':{t:v+tr for t,v in hs.items()}})
center=(ranges[0][0]+ranges[-1][1])*.5
allh=[]
for r in recipe:
 r['translate_xz_m'][1]-=center
 for v in r.pop('_hulls').values():v[:,1]-=center;allh.append(v)
bounds=np.ptp(np.concatenate(allh),axis=0);assert bounds[1]>2.5*bounds[0]and bounds[1]<.85
layout={'asset_id':aid,'name':'Brackenpass swept glazing tail','use':'Inert five-piece narrow shop-front sweep tail from original window pane pieces; no new glass shades, no physical gameplay collision, no destruction function. Distinct elongated alignment and five-piece clear/pale subset of earlier seven-piece broad original Harthfen scatter.','candidate_only':True,'source_original_scene':spec['source_original_scene'],'source_components':recipe,'source_assembled_plan_width_depth_m':bounds.tolist(),'native_pixel_or_optical_review':'NOT_RUN','original_source_holds_remain':True,'fixture_origin_m':[1.42,.1,-1.27],'candidate_scene_path':canonical+'/'+aid+'.tscn'}
ls=[f'[gd_scene load_steps={3*len(recipe)+3} format=3]',''];ref=lambda path:os.path.relpath(path,canonical)
ls.append(f'[ext_resource type="Material" path="{ref(recipe[0]["original_material_paths"]["Far"])}" id="far"]')
ls.append(f'[ext_resource type="Material" path="{ref(next(r["original_material_paths"]["Far"]for r in recipe if r["name"]=="PaleChip"))}" id="fargreen"]')
for r in recipe:
 for t in ['Near','Far']:ls.append(f'[ext_resource type="ArrayMesh" path="{ref(r["original_mesh_paths"][t])}" id="mesh{t}{r["name"]}"]')
 ls.append(f'[ext_resource type="Material" path="{ref(r["original_material_paths"]["Near"])}" id="mat{r["name"]}"]')
ls+=['','[node name="Brackenpass_Swept_Glazing_Tail" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/baseline_candidate_only = true','metadata/integrated = false','metadata/use = "Inert visual-only shelf/window sweep debris. Original exact five source glass shard mesh/material pairs, no collider or interaction."']
for r in recipe:
 n=r['name'];a=math.radians(r['yaw_deg']);c,s=math.cos(a),math.sin(a);x,z=r['translate_xz_m'];v=[c,0,s,0,1,0,-s,0,c,x,0,z];ls+=['',f'[node name="{n}" type="Node3D" parent="."]',f'transform = Transform3D({", ".join(f"{k:.9f}"for k in v)})']
 for t in ['Near','Far']:
  ls+=['',f'[node name="{t}" type="MeshInstance3D" parent="{n}"]',f'mesh = ExtResource("mesh{t}{n}")','material_override = ExtResource("'+('mat'+n if t=='Near'else ('fargreen' if n=='PaleChip'else 'far'))+'")','cast_shadow = 0','sorting_use_aabb_center = true',f'visibility_range_begin = {0. if t=="Near"else 1.85}',f'visibility_range_end = {1.85 if t=="Near"else 9.}']
f=P/'production'/f'{aid}.tscn';f.write_text('\n'.join(ls)+'\n');layout['actual_new_scene_sha256']=sha(f.read_bytes());(P/'author/layout.json').write_text(json.dumps(layout,indent=2)+'\n');print('actual original-pair source plan bounds m',bounds.tolist(),'new scene bytes',f.stat().st_size)
