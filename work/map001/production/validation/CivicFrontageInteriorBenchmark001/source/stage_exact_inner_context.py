"""One isolated shared native import; prior verified source refs hardlinked only,
exact previous archived import settings ephemeral. No new donor body acquisition."""
from pathlib import Path
import sys,os,shutil,json,hashlib,zipfile,re,time
w,q,h=map(lambda p:Path(p).resolve(),sys.argv[1:4]);t0=time.monotonic();r=w/'world-recovery-3';old=r/'assemblies/civic-frontage-benchmark-001/source/actual-frontage-source-lock.json';sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(old.read_bytes())=='97970a12330e73211b1f6f4f7172765bafcefd50d88337d853eb788f6d470936'
prior=json.loads(old.read_text())['entries'];assert len(prior)==306
h.mkdir(parents=True,exist_ok=True);assert not list(h.iterdir())
archive=w/'arch-recovery/Map001-Wicklow-Court-A-WALL-008-Complete-Editable-and-Godot-Receiver.zip';assert sha(archive.read_bytes())=='d9f7737f96d960ece1b47d128daaa7af7eed543a25ba2dff90d83a45bdaded6b'
z=zipfile.ZipFile(archive);receipt=json.loads(z.read('Archive-receipt.json'))['members'];oldp='Editable-sources/work/map001/assets/01/A-WALL-008/r1.4-assembled/checks/assembled-unaltered-host-sources.json';assert sha(z.read(oldp))=='bdd592c309a4e25ea3f8edd1859d9bee55ad4ce1a5640191c819c52f80b6e6ab';previous=json.loads(z.read(oldp))['resources']
pins={};side_master_preserved=[];addedraw=0;side_new=0;aliases=[]
def add(k,p,r,origin,side=False):
 assert p.is_file() and len(p.read_bytes())==r['bytes'] and sha(p.read_bytes())==r['sha256'],(k,p,'source mismatch')
 if k in pins:
  assert pins[k]['sha256']==r['sha256'] and pins[k]['bytes']==r['bytes'],(k,'conflict')
  return
 dest=h/k;dest.parent.mkdir(parents=True,exist_ok=True)
 if side:shutil.copyfile(p,dest)
 else:os.link(p,dest)
 pins[k]={'source_path':str(p.relative_to(w)),'sha256':r['sha256'],'bytes':r['bytes'],'origin':origin,'ephemeral_import_sidecar':side}
def archived_settings(k,pin):
 b=z.read('Godot-project/'+k);assert sha(b)==pin['sha256']and len(b)==pin['bytes']
 p=h.parent/(h.name+'-exact-archived-import-settings')/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return p
for k,v in prior.items():
 p=w/v['source_path']
 if v['ephemeral_import_sidecar']and (not p.exists()or sha(p.read_bytes())!=v['sha256']):
  assert receipt.get('Godot-project/'+k,{}).get('sha256')==v['sha256'],(k,'original import settings no longer exact')
  p=archived_settings(k,v)
 add(k,p,v,'retained exact original CivicFrontage source path pin',v['ephemeral_import_sidecar'])
host=w/'arch-recovery/wicklow/Godot-project';orig=host/'PF_WicklowStreetRoom_008.tscn'
assert sha(orig.read_bytes())=='3db75a215c9ebaba5e1b7b7e418fcf3fc4b1cd34808da28d8c5a41a7a97532c4'
scene=q/'production/PF_Map001_CivicFrontageInteriorBenchmark001.tscn';rec=json.loads((q/'source/exact-original-inner-placement-register.json').read_text());assert sha(scene.read_bytes())==rec['new_detached_scene_sha256']
paths=[re.search(r'path="res://([^"]+)"',t).group(1)for t in rec['same_original_ext_resources']]
allraw={};seen=set();stack=paths[:]
while stack:
 k=stack.pop()
 if k in seen:continue
 seen.add(k);p=host/k;rp=receipt['Godot-project/'+k];assert previous[k]['sha256']==rp['sha256'] and previous[k]['bytes']==rp['bytes']
 b=p.read_bytes();assert sha(b)==rp['sha256']==sha(z.read('Godot-project/'+k))and len(b)==rp['bytes']
 add(k,p,rp,'exact original retained Wicklow room archive plus previous assembled-source registry')
 allraw[k]=rp
 if k not in prior:addedraw+=1
 if p.suffix in ['.tscn','.tres','.gd','.gdshader']:
  text=b.decode();stack.extend(re.findall(r'"res://([^"\n]+)"',text))
  if p.suffix in ['.tscn','.tres']:
   for s in re.findall(r'\[ext_resource[^\]]*path="([^"]+)"',text):stack.append(s[6:]if s.startswith('res://')else os.path.normpath(str(Path(k).parent/s)))
 if p.suffix=='.obj':
  for line in b.decode().splitlines():
   if line.startswith('mtllib '):stack.append(os.path.normpath(str(Path(k).parent/line[7:].strip())))
 side=k+'.import';rp_side=receipt.get('Godot-project/'+side)
 if rp_side:
  dat=z.read('Godot-project/'+side);assert sha(dat)==rp_side['sha256']
  if side in pins:
   if pins[side]['sha256']!=rp_side['sha256']:side_master_preserved.append({'path':side,'retained_current_master_import_sha256':pins[side]['sha256'],'earlier_room_archive_import_sha256':rp_side['sha256'],'cause':'Preserve proved current original master import settings for shared exact raw body; no substitution/claim of identical sidecar.'})
  else:add(side,archived_settings(side,rp_side),rp_side,'exact archived original room import setting',True);side_new+=1
assert len(allraw)==104 and addedraw==73
add(scene.name,scene,{'sha256':sha(scene.read_bytes()),'bytes':scene.stat().st_size},'new detached exact-original-inner placement wrapper')
(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Civic existing source inner context benchmark"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
rec={'scope':'One isolated shared import of exact original master (306 existing pins), original room 104 exact raw source paths of which 31 already master, 73 additional EXISTING, exact archived required sidecars, one new wrapper text only. No original stock duplicated in deliverable.','prior_civic_master_source_lock_sha256':sha(old.read_bytes()),'original_room_full_prior_assembled_source_lock_sha256':sha(z.read(oldp)),'exact_prior_archive_sha256':sha(archive.read_bytes()),'original_prior_furnished_room_native_receipt_sha256':'bd108aee636d416863631604c76f59040bdf1fae8fae48ef43e9ddc413f9bdd5','main_and_staging_at_start':'de29c3e17659187babb56b7487f8b2b5adf36017','new_exact_existing_raw_body_count':addedraw,'common_existing_raw_body_count':31,'new_ephemeral_archived_sidecars':side_new,'retained_current_master_import_setting_differences':side_master_preserved,'source_entry_count':len(pins),'actual_logical_linked_existing_bytes':sum(p['bytes']for p in pins.values()),'all_source_pins':pins,'staging_elapsed_wall_s':time.monotonic()-t0}
(q/'source/actual-inner-context-source-lock.json').write_text(json.dumps(rec,indent=2)+'\n')
print('Exact',len(pins),'source entries. Prior raw31, additional actual raw73, archived settings',side_new,'seconds',rec['staging_elapsed_wall_s'])
