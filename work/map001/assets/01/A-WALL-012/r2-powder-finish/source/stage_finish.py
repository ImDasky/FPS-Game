"""Stage optional native inheritance and exact existing shared authored K004 in disposable original Westbrook R1 Godot host. No stock committed here. Existing files may only be reused if byte-identical; no R1 edits. Takes exact original R1 dir, pinned existing shader dir, verified disposable host."
"""
from pathlib import Path
import json,hashlib,sys,shutil
D=Path(__file__).resolve().parents[1]; R,donor,host=map(Path,sys.argv[1:]);lock=json.loads((D/'source/exact-finish-source-lock.json').read_text())
def E(f):b=f.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()}
def pin(p,e):assert all(E(p)[k]==v for k,v in e.items() if k in ('bytes','sha256','git_blob_sha1')),p
def safe(dst,b):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert dst.read_bytes()==b,dst
 else:dst.write_bytes(b)
for path,e in lock['original_westbrook'].items():pin(R/path,e)
for name,e in lock['registered_materials'].items():
 if 'relative_host' in e:pin(host/e['relative_host'],e)
 else:
  p=donor/name;pin(p,e)
  if name.endswith(('.gdshader','.gdshaderinc')):safe(host/'shared/Map001/K-PAINTED_SURFACE-004'/name,p.read_bytes())
# Validate existing R1 exact runtime bytes, then add only new distinct names.
base=host/'assets/map001/architecture/A-WALL-012/Westbrook';new=base/'OptionalPowder';
for path,e in lock['original_westbrook'].items():
 if path.startswith('native/') and path.endswith(('.obj','.tscn')):pin(base/Path(path).name,e)
for f in (D/'native').iterdir():safe(new/f.name,f.read_bytes())
oldfixture=R/'fixtures/PF_WestbrookPairedActualReceiver_012.tscn';sf=oldfixture.read_text();srcpath='res://assets/map001/architecture/A-WALL-012/Westbrook/PF_URB_WestbrookVentilatedServiceFacade_012.tscn';assert sf.count(srcpath)==1;sf=sf.replace(srcpath,'res://assets/map001/architecture/A-WALL-012/Westbrook/OptionalPowder/PF_URB_WestbrookOptionalPowderFacade_012.tscn');fixture='PF_WestbrookOptionalPowderActualReceiver_012.tscn';safe(host/fixture,sf.encode());safe(D/'fixtures'/fixture,sf.encode())
# Original ray physics code unchanged, only fixture path + cassette-specific material expectation revised. 
vr=R/'fixtures/verify_westbrook.gd'; old=vr.read_text(); needle='  var m=n.material_override as StandardMaterial3D\n  test(k+" original shared actual PBR maps",m and m.albedo_texture and m.roughness_texture and m.normal_texture and m.ao_texture)\n  if k.begins_with("Cassette") or k in ["Vent","Rails","Baffles","Flashings"]:\n   test(k+" actual original zinc metallic map",m.metallic_texture!=null and m.metallic_texture.resource_path.ends_with("Zinc_Weathered_001_Metallic.png"))'; assert old.count(needle)==1
newmat='''  if k.begins_with("Cassette"):
   var pmat=n.material_override as ShaderMaterial
   var fcol=pmat.get_shader_parameter("field_color") as Texture2D if pmat else null
   var frgh=pmat.get_shader_parameter("field_roughness") as Texture2D if pmat else null
   var fnrm=pmat.get_shader_parameter("field_normal") as Texture2D if pmat else null
   var original=load("res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres") as StandardMaterial3D
   test(k+" exact original factory powder textures share resource handles",pmat and original and fcol==original.albedo_texture and frgh==original.roughness_texture and fnrm==original.normal_texture and fcol.get_width()==512 and frgh.get_width()==512 and fnrm.get_width()==512)
   test(k+" exact K004 metric UV1m per native UV, physical 64mm tile, original dielectric coating",pmat and pmat.shader.resource_path.ends_with("MAT_URB_Powder_MetricUV_004.gdshader") and pmat.get_shader_parameter("metres_per_uv")==Vector2.ONE and is_equal_approx(pmat.get_shader_parameter("relief_scale"),1.) and is_zero_approx(pmat.get_shader_parameter("roughness_offset")))
  else:
   var m=n.material_override as StandardMaterial3D
   test(k+" original shared actual PBR maps",m and m.albedo_texture and m.roughness_texture and m.normal_texture and m.ao_texture)
   if k in ["Vent","Rails","Baffles","Flashings"]:
    test(k+" actual original zinc metallic map",m.metallic_texture!=null and m.metallic_texture.resource_path.ends_with("Zinc_Weathered_001_Metallic.png"))'''
vo=old.replace(needle,newmat).replace('PF_WestbrookPairedActualReceiver_012.tscn',fixture); safe(D/'fixtures/verify_westbrook_optional_powder.gd',vo.encode());safe(host/'verify_westbrook_optional_powder.gd',vo.encode())
exp=(R/'fixtures/read_westbrook_actual.gd').read_text();assert exp.count('PF_WestbrookPairedActualReceiver_012.tscn')==1; exp=exp.replace('PF_WestbrookPairedActualReceiver_012.tscn',fixture);safe(D/'fixtures/read_westbrook_optional_powder.gd',exp.encode());safe(host/'read_westbrook_optional_powder.gd',exp.encode());print('STAGED OPTIONAL MATERIAL ONLY',new,fixture)

# Independent additionally checks exact both tiers source arrays/material assignment and original collider.
safe(host/"verify_westbrook_powder_scope.gd",(D/"fixtures/verify_westbrook_powder_scope.gd").read_bytes())
