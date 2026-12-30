from pathlib import Path
import sys,json,hashlib,shutil
D=Path(__file__).resolve().parents[1];N=D/'native'
stock,old,shared,host=map(lambda p:Path(p).resolve(),sys.argv[1:5])
assert not host.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=json.loads((N/'geometry.json').read_text())
prior=json.loads((old/'native/geometry.json').read_text());assert sha(old/'native/geometry.json')==j['original_geometry_sha256']
for tier,r in j['roles'].items():assert sha(old/'native'/prior['roles'][tier]['file'])==r['original_source_sha256'] and sha(N/r['file'])==r['sha256']
up=json.loads((shared/'conversion.json').read_text());assert sha(shared/'conversion.json')==j['source_conversion_receipt_sha256']
for r in up['roles']:assert sha(shared/r['runtime_filename'])==r['sha256']
old_lock=json.loads((old/'source/existing-stock-lock.json').read_text());assert all(sha(stock/p)==e['sha256'] for p,e in old_lock['files'].items())
for p in stock.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(stock)
 if '.godot' in q.parts or p.suffix=='.log':continue
 dst=host/q;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
relshared=Path('work/map001/assets/03/shared-source/polyhaven/distressed_painted_planks/runtime-2k')
ss=host/relshared;ss.mkdir(parents=True)
# Source-only height deliberately not staged in the actual master host; only four material roles.
for r in up['roles']:
 if r['role']=='disp':continue
 for name in [r['runtime_filename'],r['runtime_filename']+'.import']:
  shutil.copy2(shared/name,ss/name)
P='res://'+str(relshared)+'/'
m='MAT_URB_AldwychRegisteredPaintedTimber_001.tres'
mat=f'''[gd_resource type="StandardMaterial3D" load_steps=5 format=3]
[ext_resource type="Texture2D" path="{P}distressed_painted_planks_basecolor_sRGB_2k.png" id="col"]
[ext_resource type="Texture2D" path="{P}distressed_painted_planks_normalGL_2k.png" id="nrm"]
[ext_resource type="Texture2D" path="{P}distressed_painted_planks_roughness_2k.png" id="rgh"]
[ext_resource type="Texture2D" path="{P}distressed_painted_planks_AO_2k.png" id="ao"]
[resource]
resource_name = "Aldwych source registered Distressed Painted Planks, CC0, physical original separate coating retained"
albedo_color = Color(1,1,1,1)
albedo_texture = ExtResource("col")
metallic = 0.0
roughness = 1.0
roughness_texture = ExtResource("rgh")
roughness_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("nrm")
normal_scale = 1.0
ao_enabled = true
ao_texture = ExtResource("ao")
ao_texture_channel = 0
ao_light_affect = 0.0
texture_repeat = false
'''
(N/m).write_text(mat)
pf='PF_URB_AldwychRegisteredPaintedTimberMaster_001.tscn'
txt=(old/'native/PF_URB_AldwychWeatheredPaintFilmMaster_001.tscn').read_text().replace('MAT_URB_AldwychWeatheredPaintFilm_001.tres',m).replace('SM_URB_AldwychWeatheredPaintFilmNear_001.obj',j['roles']['Near']['file']).replace('SM_URB_AldwychWeatheredPaintFilmFar_001.obj',j['roles']['Far']['file']).replace('AldwychWeatheredPaintFilmMaster001','AldwychRegisteredPaintedTimberMaster001').replace('additional thin authored exterior paint film only','same exact thin physical exterior paint film, only real-source optical UV and material updated')
(N/pf).write_text(txt)
dest=host/'assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/RegisteredPaintedTimberMaster';dest.mkdir(parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.import','.tscn','.tres']:shutil.copy2(p,dest/p.name)
original=stock/'PF_AldwychWeatheredMasterActualReceiver_001.tscn';orig=original.read_text()
oldres='res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/PaintFilmMaster/PF_URB_AldwychWeatheredPaintFilmMaster_001.tscn'
newres='res://assets/map001/architecture/A-WINDOW_GLASS_SHUTTER-001/Aldwych/RegisteredPaintedTimberMaster/'+pf
assert orig.count(oldres)==1
f='PF_AldwychRegisteredPaintedTimberReceiver_001.tscn'
candidate=orig.replace(oldres,newres)
(D/'fixtures'/f).write_text(candidate);(host/f).write_text(candidate)
# Keep original R2 fixture and R1.1 control source exact. R3 separate geometry proof.
(host/'registered-paint-geometry.json').write_text(json.dumps(j,indent=2)+'\n')
pins={str(p.relative_to(host)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in ss.iterdir() if p.suffix=='.png'}
lock={'scope':'R2 original full physical+native texture dependency pins, shared runtime roles only reference original one canonical source; no new material source copies published.','r2_source_geometry_sha256':sha(old/'native/geometry.json'),'r2_original_fixture_sha256':sha(original),'r2_existing_stock_lock_sha256':sha(old/'source/existing-stock-lock.json'),'r2_original_mesh_sha256':{k:r['sha256'] for k,r in prior['roles'].items()},'shared_verified_runtime_checkpoint':'de29c3e17659187babb56b7487f8b2b5adf36017','shared_conversion_json_sha256':sha(shared/'conversion.json'),'host_shared_roles':pins,'original_stock_file_count':len(old_lock['files']),'renderer_sha256':old_lock['renderer_sha256']}
(D/'source/existing-source-lock.json').write_text(json.dumps(lock,indent=2)+'\n')
print('Staged exact old fixture and four registered canonical source roles')
