"""Build explicit source-side six-original profile from exact verified BOM and actual imported host raw bodies, preserving prior strict named native scripts and original receipts."""
from pathlib import Path
import os,json,hashlib,re,numpy as np
P=Path(__file__).resolve().parents[1];root=Path(os.environ['FAMILY_PROJECT_WORKSPACE']);host=Path(os.environ['FAMILY_EXISTING_IMPORTED_HOST']);props=root/'props-recovery-2';bom_path=props/'map001-civic-frontage-family-bom.json';bom=json.loads(bom_path.read_text());integ=root/'integration-1229/work/map001/production/tools/cold_asset_closure/civic-nine-pilot-manifest.json';witness=root/'integration-1229/work/map001/production/tools/cold_asset_closure/civic-nine-canonical-pin-witness.json';sha=lambda b:hashlib.sha256(b).hexdigest();a0=bom['family_members'][3:];assert len(a0)==6
settings={
'Orchard Mews':{'seat_role':'seal','seat_axis':2,'seat_points':[[-.202,-.09,0],[-.154,.041,0],[.154,-.037,0],[.202,.096,0]],'negative_shift_m':.04,'family_interface':'two wall pads, distinct weather hood and hem','far_max_ratio':.5,'print_sizes':{'face':[1536,1024],'notice':[1024,512]},'distinct_probes':[{'name':'Actual recessed board insert','role':'face','start':[.194,.108,.095],'end':[.194,.108,.015],'axis':2,'range':[.0374,.0386]},{'name':'Actual separate projecting sloped hood','role':'paint','start':[.016,.28,.067],'end':[.016,.12,.067],'axis':1,'range':[.173,.186]},{'name':'Actual rounded forward weather hem','role':'paint','start':[.016,.174,.11],'end':[.016,.174,.06],'axis':2,'range':[.079,.083]}]},
'Havencross':{'seat_role':'pad','seat_axis':2,'seat_points':[[-.03,-.11,0],[-.015,.04,0],[.015,-.04,0],[.03,.11,0]],'negative_shift_m':.04,'family_interface':'wall pad; dual projecting support and double-sided art','far_max_ratio':.5,'print_sizes':{'face':[896,560]},'distinct_probes':[{'name':'Both opaque face plates actually intersect positive','role':'face','start':[.06,.071,.32],'end':[-.005,.071,.32],'axis':0,'range':[.0118,.013]},{'name':'Both opaque face plates actually intersect negative','role':'face','start':[-.06,.071,.32],'end':[.005,.071,.32],'axis':0,'range':[-.013,-.0118]},{'name':'True opening between projecting supports','role':'all','start':[.06,0,.076],'end':[-.06,0,.076],'expect_empty':True}]},
'Brookmere Lane':{'seat_role':'seal','seat_axis':2,'seat_points':[[-.05,-.079,0],[-.021,.026,0],[.019,-.027,0],[.052,.078,0]],'negative_shift_m':.04,'family_interface':'wall plate, opaque recessed fixed insert; no illumination','far_max_ratio':.5,'print_sizes':{},'distinct_probes':[{'name':'Actual opaque fixed insert underside','role':'opal','start':[.017,-.09,.285],'end':[.017,.086,.285],'axis':1,'range':[.047,.065]},{'name':'Cast rim physically below opaque insert','role':'cast','start':[.161,-.09,.287],'end':[.161,.083,.287],'axis':1,'range':[.037,.048]},{'name':'True outside hood empty','role':'all','start':[.217,-.08,.291],'end':[.217,.239,.291],'expect_empty':True}]},
'Branwick Square':{'seat_role':'cast','seat_axis':1,'seat_points':[[-.151,0,-.121],[-.067,0,.102],[.097,0,-.121],[.149,0,.102]],'negative_shift_m':.025,'family_interface':'grade plinth; unobstructed canopy mouth/independent liner','far_max_ratio':.55,'print_sizes':{},'distinct_probes':[{'name':'Actual front/back unobstructed canopy mouth','role':'all','start':[.017,.747,.31],'end':[.017,.747,-.31],'expect_empty':True},{'name':'Actual recessed liner floor','role':'liner','start':[.013,.745,.032],'end':[.013,.025,.032],'axis':1,'range':[.099,.101]},{'name':'Actual cap roofs over aperture','role':'cast','start':[.037,1.03,.083],'end':[.037,.791,.083],'axis':1,'range':[.817,.906]}]},
'Kinsley Mews':{'seat_role':'base','seat_axis':1,'seat_points':[[-.14,0,-.021],[-.061,0,-.021],[.075,0,-.021],[.139,0,-.021]],'negative_shift_m':.025,'family_interface':'grade plinth; actual curved front aperture with independent liner','far_max_ratio':.55,'print_sizes':{},'distinct_probes':[{'name':'Actual through hole clear at centered column','role':'paint','start':[0,.086+(.647-.086)/8.*3.5,.128+.017],'end':[0,.086+(.647-.086)/8.*3.5,.128-.009],'expect_empty':True},{'name':'Actual deep empty D-liner floor','role':'liner','start':[.017,.74,-.012],'end':[.017,.075,-.012],'axis':1,'range':[.109,.111]}]},
'Rookery Court':{'seat_role':'mortar','seat_axis':1,'seat_points':[[float(.31*np.sin(.192+i*np.pi/2)),0,float(.31*np.cos(.192+i*np.pi/2))]for i in range(4)],'negative_shift_m':.025,'family_interface':'grade plinth; circular open interior, individual masonry and recessed mortar','far_max_ratio':.5,'print_sizes':{},'distinct_probes':[{'name':'Visible actual interior floor, no hidden cap','role':'all','start':[.19,.60,0],'end':[.19,-.03,0],'axis':1,'range':[.0814,.0826]},{'name':'Outside physical planter footprint','role':'all','start':[.61,.7,0],'end':[.61,-.02,0],'expect_empty':True}]}}
verifiers={'Orchard Mews':('brookmere/production/verify_orchard.gd','orchard/source-handoff.json'),'Havencross':('havencross-r2/production/verify_havencross.gd','havencross-r2/source-handoff.json'),'Brookmere Lane':('brookmere/production/verify_brookmere_r11.gd','brookmere-complete-ordinary-handoff-index.json'),'Branwick Square':('branwick-r11/production/verify_branwick.gd','branwick-complete-ordinary-handoff-index.json'),'Kinsley Mews':('brookmere/production/verify_kinsley_r11.gd','kinsley-complete-ordinary-handoff-index.json'),'Rookery Court':('rookery-court-r2/production/verify_rookery.gd','rookery-court-r2/source-handoff.json')}
def find_pin(obj,sha0):
 if isinstance(obj,dict):
  if obj.get('sha256')==sha0 and obj.get('canonical_path') and obj.get('bytes'):return obj
  for v in obj.values():
   q=find_pin(v,sha0)
   if q:return q
 elif isinstance(obj,list):
  for v in obj:
   q=find_pin(v,sha0)
   if q:return q
 return None
runtime_pins={};cfg=[];special=[];local={}
# Source declaration resolver: inherited original scene resource paths from actual exact input files, then exact revision overlay props by node name.
def parse_scene(path,closure):
 b=(host/path).read_bytes();assert closure[path]['sha256']==sha(b);txt=b.decode();segments=re.split(r'\n(?=\[)',txt);ext={};sub={};nodes={};rootname=None
 for seg in segments:
  h=seg.splitlines()[0]if seg.splitlines()else ''
  if h.startswith('[ext_resource '):
   m=re.search(r'type="([^"]+)" path="([^"]+)" id="([^"]+)"',h);assert m,h;ext[m[3]]={'type':m[1],'path':m[2].removeprefix('res://')}
  elif h.startswith('[sub_resource '):
   m=re.search(r'type="([^"]+)" id="([^"]+)"',h);assert m;sub[m[2]]=m[1]
  elif h.startswith('[node '):
   name=re.search(r'name="([^"]+)"',h)[1];m=re.search(r'parent="([^"]+)"',h);parent=m[1]if m else None;key=name if parent in (None,'.')else parent+'/'+name;t=re.search(r'type="([^"]+)"',h);i=re.search(r'instance=ExtResource\("([^"]+)"\)',h)
   if parent is None:
    rootname=name
    if i:
     source=ext[i[1]]['path'];nodes.update(parse_scene(source,closure))
   info=nodes.setdefault(key,{'name':name,'parent':parent})
   if t:info['type']=t[1]
   for k in ['mesh','material_override','shape']:
    v=re.search(r'^'+k+r' = (ExtResource|SubResource)\("([^"]+)"\)',seg,re.M)
    if v:info[k]=ext[v[2]]['path']if v[1]=='ExtResource'else sub[v[2]]
   for k in ['collision_layer','collision_mask']:
    v=re.search(r'^'+k+r' = (\d+)',seg,re.M)
    if v:info[k]=int(v[1])
 return nodes
for a in a0:
 name=a['name'];asset=a['asset_id'];pr=settings[name];closure=a['runtime_direct_resource_closure'];scene=a['source_scene']['runtime_path'];decl=a['declared_current_body_import_sidecars'];allpins={**closure,**{x['runtime_path']:x for x in decl}}
 for path,r in allpins.items():
  b=(host/path).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'];row={'fixture_path':path,'canonical_path':r['canonical_path'],'bytes':r['bytes'],'sha256':r['sha256'],'git_blob':r['git_blob'],'assets':[asset]}
  if path in runtime_pins:assert runtime_pins[path]['sha256']==r['sha256'];runtime_pins[path]['assets'].append(asset)
  else:runtime_pins[path]=row
 nodes=parse_scene(scene,closure);roles={}
 for key,n in nodes.items():
  if n.get('type')!='MeshInstance3D':continue
  tier,role=n['name'].split('_',1);assert tier in ['Near','Far']and role in a['material_roles'];mp=n['mesh'];mat=n['material_override'];assert mp in closure and mat in closure;raw=(host/mp).read_bytes();v=[];uv=[];f=[];ft=[]
  for l in raw.decode().splitlines():
   if l.startswith('v '):v.append([float(x)for x in l.split()[1:]])
   elif l.startswith('vt '):u,t=map(float,l.split()[1:]);uv.append([u,1-t])
   elif l.startswith('f '):q=[q.split('/')for q in l.split()[1:]];f.append([int(x[0])-1 for x in q]);ft.append([int(x[1])-1 for x in q])
  v=np.asarray(v);uv=np.asarray(uv);tri=uv[np.asarray(ft)];d=tri[:,1:]-tri[:,:1];area=np.abs(d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0]);mt=(host/mat).read_text();requirements=[k for k in ['albedo_texture','roughness_texture','normal_texture','ao_texture','metallic_texture']if re.search('^'+k+r'\s*=\s*ExtResource',mt,re.M)]
  assert all(k in requirements for k in ['albedo_texture','roughness_texture','normal_texture']);group_count=max(1,sum(x.startswith('o ')for x in raw.decode().splitlines()));roles[key]={'role':role,'tier':tier,'mesh_path':mp,'material_path':mat,'exact_source_sha256':closure[mp]['sha256'],'expected_triangles':len(f),'expected_source_component_groups':group_count,'expected_local_min_m':v.min(0).tolist(),'expected_local_max_m':v.max(0).tolist(),'expected_source_native_uv_min':uv.min(0).tolist(),'expected_source_native_uv_max':uv.max(0).tolist(),'original_source_uv_zero_area_triangles':int((area<1e-10).sum()),'uv_policy':'original exact source extent; unit chart or physically tiled retains actual original bounds','required_pbr_channels':requirements}
 for tier in ['Near','Far']:assert sum(x['expected_triangles']for x in roles.values()if x['tier']==tier)==a['triangles'][tier]
 nrole=[r for r in roles.values()if r['tier']=='Near'];bound=np.asarray([[min(r['expected_local_min_m'][i]for r in nrole)for i in range(3)],[max(r['expected_local_max_m'][i]for r in nrole)for i in range(3)]]);assert np.max(np.abs(bound-np.asarray(a['bounds_xyz_m'])))<.000075
 body=next(v for v in nodes.values()if v.get('type')=='StaticBody3D');cs={v['name']:v['shape']for v in nodes.values()if v.get('type')=='CollisionShape3D'and v.get('parent')==body['name']};assert len(cs)==a['static_collision_shape_count'];r0=a['current_native_evidence']['receipt'];rec=next(x for x in props.rglob(Path(r0['canonical_path']).name)if x.is_file()and x.stat().st_size==r0['bytes']and sha(x.read_bytes())==r0['sha256']);old=json.loads(rec.read_text());assert old['failed']==0 and old['passed']==old['total']==a['current_native_evidence']['passed']
 source=props/verifiers[name][0];b=source.read_bytes();script_pin=find_pin(json.loads((props/verifiers[name][1]).read_text()),sha(b));assert script_pin and script_pin['bytes']==len(b);sid=asset
 local[sid]={'specialized_script_local':str(source),'prior_receipt_local':str(rec)}
 special.append({'asset_id':asset,'source_script_canonical_path':script_pin['canonical_path'],'source_script_sha256':sha(b),'source_script_git_blob':script_pin['git_blob'],'source_script_bytes':len(b),'old_native_receipt':r0,'old_gate_names':[g['name']for g in old['gates']],'old_gate_count':old['total'],'wall_receiver_required':name in ['Orchard Mews','Havencross','Brookmere Lane'],'grade_receiver_required':name in ['Kinsley Mews','Rookery Court']})
 cfg.append(pr|{'asset_id':asset,'name':name,'selected_revision':a['selected_revision'],'scene_path':scene,'collision':{'body_path':body['name'],'layer':body.get('collision_layer',1),'mask':body.get('collision_mask',1),'shape_types':cs},'roles':roles,'lod':[a['lod_range_begin_m'],a['lod_range_end_m']],'original_native_receipt_sha256':r0['sha256'],'original_native_receipt_passed':old['passed'],'expected_total_triangles':a['triangles']})
print('profile expected groups',[(x['name'],len(x['roles']),sum(r['expected_source_component_groups']for r in x['roles'].values()),x['original_native_receipt_passed'])for x in cfg],flush=True)
# Existing actual receiver source SHA independently checked, not copied into support repo.
wall=props/'brookmere/production/PF_ExactWicklowCollisionReceiver.tscn';grade=root/'clutter-1229/receiver/threshold/shopfront_threshold.gd';assert sha(wall.read_bytes())=='2be7cc76f2c5ba7872fe379b37a1562706efbe0a3554682aa28bd5af15ba19b0'and sha(grade.read_bytes())=='11b4c314fb86facb0194fff6a2405384a61e13ece4aafbafcf2ea8e0f7c38aa8'
local['exact_receiver_wall_local']=str(wall);local['exact_receiver_grade_local']=str(grade)
(P/'author/family-six-profile.json').write_text(json.dumps({'family':'Map001_civic_frontage_remaining_six','profile_version':2,'unit':'meter','up_axis':'Y','shape_bounds_tolerance_m':.000075,'uv_extent_tolerance':.001,'uv_zero_area_threshold':1e-10,'direct_surface_world_m_to_mm':1000.,'seat_plane_tolerance_m':.00035,'assets':cfg,'scope':'Exact source role profiles, existing held assets. Family compatibility only, specialized original gate replay separately. No visual acceptance.'},indent=2)+'\n');(P/'author/exact-source-and-specialized-pins.json').write_text(json.dumps({'bom_sha256':sha(bom_path.read_bytes()),'existing_integration_manifest_sha256':sha(integ.read_bytes()),'existing_integration_current_body_witness_sha256':sha(witness.read_bytes()),'exact_raw_fixture_paths':list(runtime_pins.values()),'specialized':special,'exact_receiver_wall_sha256':sha(wall.read_bytes()),'exact_receiver_grade_sha256':sha(grade.read_bytes())},indent=2)+'\n');Path(os.environ['FAMILY_SPECIALIZED_LOCAL_PATHS']).write_text(json.dumps(local,indent=2)+'\n');print('source fixture paths',len(runtime_pins),'bytes',sum(x['bytes']for x in runtime_pins.values()),'existing original specialized gates',sum(x['old_gate_count']for x in special),flush=True)
