"""Reuse exact original retained interior placement records, not an authored new layout.
Do not include original exterior/front/street, camera, environment or lights from donor."""
from pathlib import Path
import sys,re,json,hashlib,zipfile
w,q=map(Path,sys.argv[1:3]);a=w/'arch-recovery';orig=a/'wicklow/Godot-project/PF_WicklowStreetRoom_008.tscn';archive=a/'Map001-Wicklow-Court-A-WALL-008-Complete-Editable-and-Godot-Receiver.zip';sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(orig.read_bytes())=='3db75a215c9ebaba5e1b7b7e418fcf3fc4b1cd34808da28d8c5a41a7a97532c4'
assert sha(archive.read_bytes())=='d9f7737f96d960ece1b47d128daaa7af7eed543a25ba2dff90d83a45bdaded6b'
with zipfile.ZipFile(archive)as z:assert z.read('Godot-project/PF_WicklowStreetRoom_008.tscn')==orig.read_bytes()
s=orig.read_text();keep=['WindowToSideStreet','InnerRearA','InnerRearB','InnerSideA','InnerSideB','Rowan04','Rowan02','Rowan24','Rowan22','MerrinCeiling','ElsenOriginalWritingTable','IdraOriginalChair']
blocks=[k for k in re.findall(r'\[node name="[^"]+"[^\]]*\][\s\S]*?(?=\n\[node|\Z)',s)if re.search(r'\[node name="([^"]+)"',k).group(1)in keep]
assert len(blocks)==12
refs={re.search(r'instance=ExtResource\("([^"]+)"\)',k).group(1)for k in blocks}
ext=[k for k in s.splitlines()if k.startswith('[ext_resource')and re.search(r'id="([^"]+)"',k).group(1)in refs];assert len(ext)==6
# Exact old master source scene as one non-mutating child, no second copy of street/front/lighting/camera.
head='[gd_scene load_steps=8 format=3]\n[ext_resource type="PackedScene" path="res://PF_Map001_CivicFrontageBenchmark001.tscn" id="context"]\n'+'\n'.join(ext)+'\n'
head+='[node name="CivicFrontageInteriorBenchmark001" type="Node3D"]\nmetadata/scope="Detached master context depth test, exact previous source frontage and original Wicklow interior child placements. No roof/foundation, production map or new asset."\n[node name="ExistingFrontage" parent="." instance=ExtResource("context")]\n[node name="InnerRoom" type="Node3D" parent="."]\nposition = Vector3(2.25, 0.1, -4)\nrotation = Vector3(0, -1.5707963267948966, 0)\n'
out=head+'\n'.join(k.replace('parent="."','parent="InnerRoom"',1).rstrip() for k in blocks)+'\n';dst=q/'production/PF_Map001_CivicFrontageInteriorBenchmark001.tscn';dst.write_text(out)
old=w/'world-recovery-3/assemblies/civic-frontage-benchmark-001/production/PF_Map001_CivicFrontageBenchmark001.tscn';assert old.is_file()
rec={'scope':'Exactly 12 existing verified original archived Wicklow inner child node records, original local transforms and source refs unchanged. Only parent switched from prior root to InnerRoom, actual master parent original Wicklow transform. Old frontage entire scene retained. No original street/camera/environment/light duplicate, no added exterior foundation/roof.','original_room_sha256':sha(orig.read_bytes()),'original_complete_archive_sha256':sha(archive.read_bytes()),'exact_old_master_scene_sha256':sha(old.read_bytes()),'new_detached_scene_sha256':sha(out.encode()),'original_inner_records':{re.search(r'\[node name="([^"]+)"',k).group(1):{'exact_parent_relative_record_sha256':sha(k.rstrip().encode()),'unchanged_original_text':k.rstrip()}for k in blocks},'same_original_ext_resources':ext}
(q/'source/exact-original-inner-placement-register.json').write_text(json.dumps(rec,indent=2)+'\n')
print('Exact 12 original room placements, 6 existing source resource roles',sha(out.encode()))
