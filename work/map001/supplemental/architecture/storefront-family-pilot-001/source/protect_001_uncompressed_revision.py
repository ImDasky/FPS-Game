from pathlib import Path
import hashlib,json,shutil,re,sys
B=Path(sys.argv[1]).resolve();H=B/'host';S=Path(__file__).resolve().parents[1];C=S/'checks';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=B/'work/map001/assets/01/A-STOREFRONT-001';old=base/'r1-first-pass-bramleycenteredpictureshop/native';new=base/'r11-first-pass-bramleycenteredpictureshop/native';assert not new.exists();shutil.copytree(old,new)
g=json.loads((old/'geometry.json').read_text());d=H/'assets/map001/architecture/A-STOREFRONT-001/BramleyCenteredPictureShop';prior={};active={}
for k,r in g['roles'].items():
 assert sha(d/r['file'])==sha(new/r['file'])==r['sha256']
 src=d/(r['file']+'.import');q=new/src.name;prev=sha(q);shutil.copy2(src,q);prior[k]=prev;t=src.read_text();cache=H/re.search(r'^path="res://(.+)"$',t,re.M).group(1)
 active[k]={'sidecar_sha256':sha(q),'prior_sidecar_sha256':prev,'source_sha256':r['sha256'],'actual_native_cache_sha256':sha(cache),'cache_size_bytes':cache.stat().st_size,'actual_params':dict(re.findall(r'^([a-z][a-z0-9_]+)=(.+)$',t.split('[params]')[1],re.M))}
 for unchanged in ['generate_tangents','generate_lods','generate_shadow_mesh']:assert active[k]['actual_params'][unchanged]=='true'
 assert active[k]['actual_params']['force_disable_mesh_compression']==('true'if k in ['Near','Far']else'false')
oldcol=g['collision_sha256'].copy()
for role,file in g['collision_outputs'].items():
 q=new/file;shutil.copy2(d/file,q);g['collision_sha256'][role]=sha(q)
assert g['collision_sha256']['Far']!=oldcol['Far']
g['previous_R1_collision_sha256']=oldcol;g['native_importer_revision']='R1.1 Near/Far compression disabled to preserve exact original authored rough door socket; all OBJ bytes unchanged.'
(new/'geometry.json').write_text(json.dumps(g,indent=2)+'\n')
p=H/'storefront-family-expected.json';e=json.loads(p.read_text());e['A-STOREFRONT-001']=g;p.write_text(json.dumps(e,indent=2)+'\n')
(C/'uncompressed-001-active-source-sidecar-revision.json').write_text(json.dumps({'scope':'Active independent R1.1 native folder contains original exact OBJ bytes and actual corrected importer settings, full local references and actual newly imported Far collision. No runtime source alias. Old R1 preserved; never use as active fit. Only Near/Far compression flags changed; no authored shape or thresholds changed.','active_revision':str(new.relative_to(B)),'active':active,'original_collision_sha256':oldcol,'active_collision_sha256':g['collision_sha256']},indent=2)+'\n')
