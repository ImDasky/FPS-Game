"""Keep the original portable receiver intact. Reuse the same native components except for two byte-
verified original primaries + additional tested secondary chart coordinates. No renderer-wide rules."""
from pathlib import Path
import sys,shutil,hashlib,json
q,original,project,staged,build=map(Path,sys.argv[1:]);assert not staged.exists();staged.mkdir(parents=True);receipt=json.loads((original/'checks/assembled-unaltered-host-sources.json').read_text())
for k,v in receipt['resources'].items():
 p=project/k;b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==v['sha256'];n=staged/k;n.parent.mkdir(parents=True,exist_ok=True);n.write_bytes(b)
for k in ['project.godot','verify_full_portal.gd','expected-wicklow-native.json']:shutil.copyfile(project/k,staged/k)
asset=Path('assets/map001/architecture/A-WALL-008');orig='PF_URB_WicklowRecessedApartmentEntry_008.tscn';name='PF_URB_WicklowRecessedApartmentEntryCharted_008.tscn';scene=(staged/asset/orig).read_text()
for role in ['RakedHeadstoneCourse','SegmentedStoneDoorReveals']:
 path='SM_URB_Wicklow'+role+'Charted_008.res';n=q/'native/WicklowOptionalLightmaps'/path;n.parent.mkdir(exist_ok=True);shutil.copyfile(build/path,n);n2=staged/asset/'WicklowOptionalLightmaps'/path;n2.parent.mkdir(exist_ok=True);shutil.copyfile(n,n2)
 before='res://'+str(asset)+'/SM_URB_Wicklow'+role+'_008.obj';after='res://'+str(asset)+'/WicklowOptionalLightmaps/'+path;assert scene.count(before)==1;scene=scene.replace(before,after)
scene=scene.replace('metadata/asset_id =','metadata/optional_static_secondary_charts = "Original physical header and reveals: all primaries unchanged; tested UV2. No lightmap texture or GPU light bake supplied."\nmetadata/asset_id =')
(staged/asset/name).write_text(scene);(q/'native'/name).write_text(scene)
file='PF_WicklowStreetRoom_008.tscn';new='PF_WicklowStreetRoomUV2_008.tscn';room=(staged/file).read_text();assert room.count(orig)==1;room=room.replace(orig,name);(staged/new).write_text(room);(q/'fixtures'/new).write_text(room)
test=(staged/'verify_full_portal.gd').read_text().replace(file,new);(staged/'verify_optional_portal.gd').write_text(test);(q/'fixtures/verify_optional_portal.gd').write_text(test)
