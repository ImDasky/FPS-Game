"""Two original passive ceramic tabletop candidates. Existing exact registered Rook source role atlas and mesh helper. Original deep TRUE oval serving dish and separate closed-and-seated sugar-pots shell/lid. No operating lid, pickup or food-use claim."""
from pathlib import Path
import os,json,hashlib,importlib.util,numpy as np,warnings,math
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));hp=Path(os.environ['ROOK_SOURCE_HELPER']);b=hp.read_bytes();assert len(b)==pins['shared_helper']['bytes']and hashlib.sha256(b).hexdigest()==pins['shared_helper']['sha256'];sp=importlib.util.spec_from_file_location('exact_original_rook_helper',hp);h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h);warnings.filterwarnings('ignore',category=DeprecationWarning)
# The oval has a genuinely raised communal-serving lip and deeper interior,
# not a recolor or scale-only variant of the existing round dinner plate.
oval={'name':'GlenmereOvalServingPlatter','purpose':'Original deep elongated communal oval ceramic serving platter with true three-dimensional closed solid shell, rolled lip, recessed dry annular elliptical foot, separate material role zones. No pickup/game interaction.','section':[(0,6),(30,6),(50,5.8),(61,4.5),(65,2.3),(67,0),(75,0),(77,1.0),(80,3.5),(86,6),(96,10),(108,16),(120,25),(129,34),(133,39),(134,41),(133.5,42.5),(132,43),(130,42.7),(128,41.5),(123,36),(116,28),(106,20),(95,15),(82,12.2),(65,11),(45,10.5),(0,10.5)],'outer':9,'inner':18,'bands':(88,44),'skip_far':[1,2,10,12,14,16,19,21,23,25],'ellipse':.0014,'lip_wobble':.17,'lip_y':36,'spout':0,'seat_probe_r':71.,'rim_height':43.,'inside_floor':10.5,'outer_mode':'cream','lod':2.75,'cull':18,'plan_scale':[1.35,.80]}
body={'name':'MerewickServiceSugarPotBody','purpose':'Original squat service ceramic pot body with true continuous hollow interior, dry annular foot, glazed rounded body and real flat annular upper lid seating lip at .080m. Not functional food preparation.','section':[(0,4.5),(22,4.5),(35,3.8),(38,2),(40,.5),(41,0),(45,0),(46,.5),(47,2.5),(51,5.3),(60,12),(66,22),(71,35),(73,48),(72,59),(67,70),(63,76),(62,79.2),(61.5,80),(57.5,80),(56.5,79.2),(55.8,77),(59,70),(63,60),(65,48),(63.8,36),(59,24),(51,16),(43,12),(30,10.5),(0,10.5)],'outer':9,'inner':19,'bands':(80,40),'skip_far':[1,2,10,12,14,16,20,22,24,26,28],'ellipse':.0016,'lip_wobble':0.,'lip_y':100,'spout':0,'seat_probe_r':43.,'rim_height':80.,'inside_floor':10.5,'outer_mode':'celadon','lod':2.8,'cull':18}
# Separate original decorative lid. Actual shallow downward under-lid rim,
# annular flat seating shoulder, closed dome and integral sculpted knob.
lid={'name':'MerewickServiceSugarPotLid','purpose':'Separate original solid fitted static lid with shallow locating rim, actual stepped annular seat, low domed crown and integral sculpted decorative knob; fixed decorative assembly, not an operational mechanism.','section':[(0,78),(30,78),(49,78),(51,76.1),(53,76.1),(54,78.5),(56,80),(62,80),(64,81.1),(65,83.5),(64.4,85.5),(62.5,87),(58,89),(50,91),(39,92.8),(29,93.5),(17,94),(12,95.5),(10,98),(10,101),(14,104),(18.5,106),(19,109),(17,112),(12,114),(0,114.5)],'outer':8,'inner':25,'bands':(80,40),'skip_far':[1,11,13,15,17,20,23],'ellipse':.0016,'lip_wobble':0.,'lip_y':120,'spout':0,'seat_probe_r':59.5,'rim_height':114.5,'inside_floor':78,'outer_mode':'celadon','lod':2.8,'cull':18,'closed_knob_top_celadon_uv':True}
def source_postprocess(path,p,r):
 v=[];u=[];n=[];f=[]
 for z in path.read_text().splitlines():
  if z.startswith('v '):v.append([float(x)for x in z.split()[1:]])
  elif z.startswith('vt '):u.append([float(x)for x in z.split()[1:]])
  elif z.startswith('vn '):n.append([float(x)for x in z.split()[1:]])
  elif z.startswith('f '):f.append([[int(q)-1 for q in x.split('/')]for x in z.split()[1:]])
 V=np.asarray(v,float);N=np.asarray(n,float);F=np.asarray(f,int);scale=np.array([*([p.get('plan_scale',[1.,1.])[0],1.,p.get('plan_scale',[1.,1.])[1]])])
 # True original physical affine ellipse and correct inverse-transpose normal transform.
 V*=scale;N/=scale;N/=np.linalg.norm(N,axis=1,keepdims=True)
 cap_patch=0
 if p.get('closed_knob_top_celadon_uv'):
  # Shared Rook original helper's pole chart is cream interior; this is an
  # exterior closed knob crown, so select original guarded CELADON rectangle.
  new_uvs={}
  for i,face in enumerate(F):
   if np.min(V[face[:,0],1])>=.1139:
    cap_patch+=1
    for corner in face:
     vi=corner[0]
     if vi not in new_uvs:
      x,z=V[vi,[0,2]]*1000;new_uvs[vi]=len(u);u.append([.2565+x*.0025,.435+z*.0025])
     corner[1]=new_uvs[vi]
 U=np.asarray(u,float);esp=V[F[:,:,0]];eu=U[F[:,:,1]]
 normals=np.cross(esp[:,1]-esp[:,0],esp[:,2]-esp[:,0]);areas=np.linalg.norm(normals,axis=1);uva=np.abs(np.cross(eu[:,1]-eu[:,0],eu[:,2]-eu[:,0]))
 assert areas.min()>1e-10 and uva.min()>1e-10
 volume=abs(np.einsum('ij,ij->i',esp[:,0],np.cross(esp[:,1],esp[:,2])).sum()/6)
 fmt=lambda x:' '.join(f'{q:.8f}'.rstrip('0').rstrip('.') if q else '0'for q in x)
 with path.open('w')as p0:
  p0.write('# Original editable true physical closed ceramic source, same exact guarded material.\n')
  p0.write('o '+p['name']+'_'+r['lod']+'\n')
  for x in V:p0.write('v '+fmt(x)+'\n')
  for x in U:p0.write('vt '+fmt(x)+'\n')
  for x in N:p0.write('vn '+fmt(x)+'\n')
  for x in F:p0.write('f '+' '.join('/'.join(str(int(j)+1)for j in i)for i in x)+'\n')
 r.update({'actual_source_profile':p,'bounds_m':[V.min(0).tolist(),V.max(0).tolist()],'actual_serialized_triangle_count':len(F),'physical_volume_cm3':float(volume*1e6),'actual_true_plan_scale_xz':scale[[0,2]].tolist(),'actual_source_native_expected_UV_minmax':[U.min(0).tolist(),U.max(0).tolist()],'actual_source_geometry_min_area2_m2':float(areas.min()),'actual_source_UV_min_area2':float(uva.min()),'actual_original_guarded_closed_knob_cap_faces':cap_patch,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
 return r
def scene(asset,parts,lod,cull):
 dest=h.HOST/'Map001/Props'/asset/(asset+'.tscn');out=['[gd_scene load_steps='+str(2+2*len(parts))+' format=3]','[ext_resource type="Material" path="../C-PLATE_CUP_BOTTLE-001/RookStoneware.tres" id="mat"]']
 for tag,p in parts:
  for t in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{t}.obj" id="{t}_{tag}"]')
 out.extend([f'[node name="{parts[0][1]["name"].replace("Body","")}" type="Node3D"]',f'metadata/asset_id = "{asset}"','metadata/placement = "Passive static tabletop decoration. Actual closed physical source mesh and body foot. Per prior servingware convention no player collision, pickup or operational lid."','metadata/approval = "Original source/native draft, actual whole visual/performance/game and integration held."','metadata/baseline_candidate_only = true','metadata/integrated = false'])
 for t in ['Near','Far']:
  for tag,p in parts:
   out.extend([f'[node name="{t}_{tag}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{t}_{tag}")','material_override = ExtResource("mat")',f'visibility_range_end = {lod if t=="Near"else cull}'])
   if t=='Far':out.append(f'visibility_range_begin = {lod}')
 dest.write_text('\n'.join(out)+'\n');return dest
results=[]
for a,parts in [('C-PLATE_CUP_BOTTLE-005',[('Dish',oval)]),('C-PLATE_CUP_BOTTLE-006',[('Body',body),('Lid',lid)])]:
 dest=assets/'02'/a/'r1-native-source-draft';h.HOST=dest/'production';h.HOST.mkdir(parents=True,exist_ok=True);(dest/'author').mkdir(exist_ok=True);(dest/'proof').mkdir(exist_ok=True)
 rows=[]
 for tag,p in parts:
  for t in ['Near','Far']:
   r=h.make_geometry(a,p,t);r['part']=tag;rows.append(source_postprocess(h.HOST/r['source_file'],p,r))
 f=scene(a,parts,parts[0][1]['lod'],parts[0][1]['cull'])
 cfg={'asset_id':a,'asset_parts':[{'tag':tag,'profile':p}for tag,p in parts],'actual_source_meshes':rows,'runtime_scene_path':str(f.relative_to(h.HOST)),'source_scene_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'receiver_actual_original':'Exact whole Linton C-TABLE-006 native source tabletop top y.7416, existing actual original static laminate receiver. Selected detached location center x=0,z=0.0, no gameplay interaction.','selected_receiver_xz':[0.,0.0],'receiver_plan_scale_xz':parts[0][1].get('plan_scale',[1.,1.]),'seat_probe_radius_m':parts[0][1]['seat_probe_r']*.001,'receiver_policy':{'foot_abs_m':.00015,'actual_visual_contact_gap_abs_m':.00015,'wrong_lift_m':.005},'actual_source_defining_scope':'True original deep oval communal dish / original squat hollow ceramic pot body plus separate closed seated lid, actual geometry not scale-only. Native scene static decor intentionally no character collision/pickup per original Rook family.'}
 (dest/'author/layout.json').write_text(json.dumps(cfg,indent=2)+'\n');results.append(cfg);print(a,[(r['part'],r['lod'],r['triangles'],r['bytes'],r['actual_original_guarded_closed_knob_cap_faces'])for r in rows])
(D/'proof/authored-two-distinct-ceramic-source.json').write_text(json.dumps({'scope':'Two original physically distinct ceramic tabletop source drafts, true original oval shape and separate fitted original body/lid. Native actual source gate pending, no optical/AAA claim.','assets':results},indent=2)+'\n')
