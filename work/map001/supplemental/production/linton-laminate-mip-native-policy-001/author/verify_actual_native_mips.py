"""Actual native mip image bytes, parent-level encoded arithmetic and real negative. Not color-management, GPU filtering, optical, texture streaming or FPS proof."""
from pathlib import Path
import json,hashlib,numpy as np,os
P=Path(__file__).resolve().parents[1];hosts=json.load(open(os.environ['LINTON_MIP_HOSTS']));r0=json.load(open(P/'proof/actual-native-three-cold-imports.json'));rows={};checks=[]
def rec(name,ok,value):checks.append({'name':name,'pass':bool(ok),'observed':value})
for mode,key in [('baseline','baseline'),('candidate','candidate'),('roughness_negative','roughness_negative')]:
 p=Path(hosts[mode])/'report';q=r0[key];out={};raws={}
 for role,r in q['textures'].items():
  b=(p/(role+'-native-raw.bin')).read_bytes();src=(p/(role+'-source-raw.bin')).read_bytes()
  rec(mode+' actual '+role+' raw native/source SHA custody',hashlib.sha256(b).hexdigest()==r['native_raw_sha256'] and hashlib.sha256(src).hexdigest()==r['source_raw_sha256'],[len(b),len(src)])
  rec(mode+' '+role+' actual native level0 equals exact decoded original source bytes',r['actual_level0_equals_source_native_format'] and b[:len(src)]==src and r['source_format']==r['native_format'],[r['native_format'],len(src)])
  actual=[];lv=[];c=r['source_level0_bytes']//(r['source_width']*r['source_height'])
  for level,data in enumerate(r['levels']):
   seg=b[data['offset']:data['offset']+data['bytes']];arr=np.frombuffer(seg,np.uint8).reshape(data['height'],data['width'],c)
   actual.append(arr)
   row={'level':level,'width':data['width'],'height':data['height'],'native_byte_sha256':hashlib.sha256(seg).hexdigest(),'bytes':len(seg),'encoded_min':int(arr.min()),'encoded_max':int(arr.max()),'encoded_channel_mean':[float(x)for x in arr.mean((0,1))]}
   if level:
    prev=actual[-2].astype(float);expected=prev.reshape(arr.shape[0],2,arr.shape[1],2,c).mean((1,3));delta=abs(expected-arr);row.update({'actual_encoded_parent_2x2_max_dn':float(delta.max()),'actual_encoded_parent_2x2_mean_dn':float(delta.mean())})
   if role=='normal':
    decoded=arr.astype(float)/127.5-1.;norm=np.linalg.norm(decoded,axis=2);row['normal_encoded_vector_length_minmax']=[float(norm.min()),float(norm.max())]
   lv.append(row)
  rec(mode+' '+role+' actual complete dimension and offset chain',len(b)==sum(x['bytes']for x in lv) and all(x['width']==max(1,1024>>x['level']) and x['height']==max(1,1024>>x['level']) for x in lv),[len(b),len(lv),lv[-1]['width']])
  rec(mode+' '+role+' actual lower-mip encoded parent 2x2 box average within .5 DN (when mips exist)',all(x['actual_encoded_parent_2x2_max_dn']<=.500001 for x in lv[1:]),max([x['actual_encoded_parent_2x2_max_dn']for x in lv[1:]]or[0.]))
  out[role]={'actual_mips':r['mipmap_count'],'actual_native_image_bytes':len(b),'native_format':r['native_format'],'actual_current_stock_source_sha256':r['source_sha256'],'actual_native_level0_sha256':lv[0]['native_byte_sha256'],'native_raw_sha256':r['native_raw_sha256'],'actual_levels':lv};raws[role]=b
 binding=[len(x['actual_same_material_mesh_nodes'])for x in q['original_native_shared_scene_bindings']];rec(mode+' two actual original scene Near/Far each bind same exact Linton material',binding==[2,2],binding)
 rows[mode]={'textures':out,'actual_native_image_bytes_total':sum(r['actual_native_image_bytes']for r in out.values()),'actual_native_scene_binding_counts':binding}
b,c,n=[rows[x]for x in ['baseline','candidate','roughness_negative']]
expect={'base':0,'roughness':0,'ao':0,'normal':10}
rec('Actual exact-current canonical baseline 3 absent sidecars, normal already mip chain',{k:v['actual_mips']for k,v in b['textures'].items()}==expect,{k:v['actual_mips']for k,v in b['textures'].items()})
rec('Actual isolated candidate full 1024-to-1 chains all four roles',all(v['actual_mips']==10 and v['actual_levels'][-1]['width']==1 for v in c['textures'].values()),{k:v['actual_mips']for k,v in c['textures'].items()})
rec('Actual independently cold wrong roughness control fails chain readiness; other three unchanged',{k:v['actual_mips']for k,v in n['textures'].items()}=={'base':10,'ao':10,'normal':10,'roughness':0},{k:v['actual_mips']for k,v in n['textures'].items()})
for role in b['textures']:
 rec(role+' exact unchanged decoded level0 across all 3 actual native cold hosts',b['textures'][role]['actual_native_level0_sha256']==c['textures'][role]['actual_native_level0_sha256']==n['textures'][role]['actual_native_level0_sha256'],b['textures'][role]['actual_native_level0_sha256'])
rec('Actual unchanged entire existing canonical Elsen original normal mip byte chain',b['textures']['normal']['native_raw_sha256']==c['textures']['normal']['native_raw_sha256']==n['textures']['normal']['native_raw_sha256'],b['textures']['normal']['native_raw_sha256'])
for role in ['base','ao','normal']:rec(role+' entire candidate and unrelated negative native chain unchanged',c['textures'][role]['native_raw_sha256']==n['textures'][role]['native_raw_sha256'],c['textures'][role]['native_raw_sha256'])
rec('Actual original material settings unchanged all 3 hosts',r0['baseline']['material_values']==r0['candidate']['material_values']==r0['roughness_negative']['material_values'],r0['candidate']['material_values'])
delta=c['actual_native_image_bytes_total']-b['actual_native_image_bytes_total']
rec('Only 3 new 1024-to-1 lower-mip chains account exact measured native image-byte delta',delta==sum(c['textures'][role]['actual_native_image_bytes']-b['textures'][role]['actual_native_image_bytes']for role in ['base','roughness','ao']),delta)
report={'scope':'Imported native image data only; no viewport output, no optical, gamma/normal filtering quality, texture VRAM or GPU performance claim. Existing normal full chain intentionally preserved exactly.','checks_total':len(checks),'checks_failed':sum(not x['pass'] for x in checks),'checks':checks,'native_image_byte_delta':delta,'native_image_byte_delta_percent':100.*delta/b['actual_native_image_bytes_total'],'modes':rows}
(P/'proof/actual-native-lower-mip-validation.json').write_text(json.dumps(report,indent=2)+'\n');print('native mip gates',report['checks_total'],report['checks_failed'],'actual native image bytes baseline/candidate/delta',b['actual_native_image_bytes_total'],c['actual_native_image_bytes_total'],delta,report['native_image_byte_delta_percent'])
assert report['checks_failed']==0
