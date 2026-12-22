"""Independent audit of registered F01 captures and native mechanical rerun.
No writes and does not execute Blender. Usage: python -B validate.py RENDER_DIR REOPENED_MECHANICAL_EVIDENCE SCENE.blend
"""
from pathlib import Path
from PIL import Image
import numpy as np
import hashlib,itertools,json,math,sys
d,reopen,source=map(Path,sys.argv[1:]);orig=d/'evidence.json'
def hd(x):return hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
assert hd(orig)=='20aadc1884dc1dde429fd9367957e5ae9b00152015e0b45389cd85c4c6aac8bf'
c=json.loads(orig.read_text());f=json.loads(reopen.read_text());baseline=c['cases']['baseline']
assert len(set(v['image']['sha256'] for v in c['cases'].values()))==3 and all(x['image']['file']==name+'.png' for name,x in c['cases'].items())
assert c['input_sha256']==f['input_sha256']==hd(source)=='4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e'
assert c['input_sha256']!=c['archived_lfs_sha256_distinct'] and c['source_unchanged'] and f['source_unchanged']
assert c['blender']==f['blender']=='4.3.2' and c['human_acceptance'] is f['human_acceptance'] is False and c['planner_changed'] is f['planner_changed'] is False
for k in c['cases']:
 b=c['cases'][k]; assert {i:a for i,a in b.items() if i!='image'}==f['cases'][k],k
 assert b['fixed_state']==baseline['fixed_state'] and b['threshold_rays']==baseline['threshold_rays'],k
 assert b['image']['sha256']==hd(d/(k+'.png')) and b['image']['bytes']==(d/(k+'.png')).stat().st_size,k
assert c['blind_case_key_not_for_reviewer']=={'A.png':'aligned','B.png':'misleading'}
assert all(hd(d/'blind'/n)==c['cases'][arm]['image']['sha256'] for n,arm in c['blind_case_key_not_for_reviewer'].items())
assert not baseline['threshold_rays']['door_center']['hit'] and baseline['threshold_rays']['left_frontage_below_window']['hit']
assert baseline['threshold_rays']['left_frontage_below_window']['object']=='05 / Tie-hole concrete.001'
def unit(x):return x/np.linalg.norm(x)
E=np.array((-.49,-8.42,1.63)); F=unit(np.array((0.,-.26,1.35))-E);R=unit(np.cross(F,[0.,0.,1.]));U=np.cross(R,F)
render=baseline['fixed_state']['render'];cam=baseline['fixed_state']['camera']
assert cam['name']=='Entry' and cam['lens_mm']==28.0 and cam['sensor_width_mm']==36.0 and cam['sensor_fit']=='AUTO'
assert render['res']==[1024,640] and render['engine']=='CYCLES' and render['device']=='CPU'
assert render['samples']==32 and render['seed']==44 and not render['denoised'] and not render['adaptive']
M=np.array(cam['matrix'])
assert np.max(np.abs(M[:3,:]-np.column_stack((R,U,-F,E))))<1e-6
W,H=render['res']; fx=W*cam['lens_mm']/cam['sensor_width_mm']
def proj(xyz):
 v=np.array(xyz)-E
 return (W*.5+fx*(v@R)/(v@F), H*.5-fx*(v@U)/(v@F))
def img(k):
 with Image.open(d/(k+'.png')) as im:
  assert im.mode=='RGB' and im.size==(W,H);return np.asarray(im,dtype=np.int16)
def seen(m):
 y,x=np.nonzero(m)
 return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None
stock=img('baseline');mask={};seq={};sc={}
ma,mb=(c['cases'][n]['marker'] for n in ('aligned','misleading'))
assert np.max(abs(np.array(mb['center_m'])-np.array(ma['center_m'])-[-3.535,0,0]))<1e-6
assert all(ma[k]==mb[k] for k in ('mesh_digest','orientation','scale','reflection_bounce_shadow_disabled'))
for name,center in {'aligned':(0,-.46,2.94),'misleading':(-3.535,-.46,2.94)}.items():
 v=c['cases'][name]['marker'];pixel=proj(center)
 assert np.max(abs(np.array(pixel)-np.array(v['projected_center_px'])))<.001
 corners=np.array([proj((center[0]+sx*.22,center[1],center[2]+sz*.10)) for sx,sz in itertools.product((-1,1),repeat=2)])
 box=[math.floor(corners[:,0].min()),math.floor(corners[:,1].min()),math.ceil(corners[:,0].max()),math.ceil(corners[:,1].max())]
 assert box==v['projected_half_open_bounds_px']
 events=v['visible_probe_positions']; assert len(events)==5 and all(x['object']=='F01 test only • chevron' for x in events)
 raw=img(name);delta=np.abs(raw-stock).max(axis=2)
 G=np.zeros((H,W),bool);x,y,X,Y=box;G[y-2:Y+2,x-2:X+2]=True
 assert not (delta[~G]>0).any()
 assert int((delta>6).sum())==c['rendered_pixel_change'][name]['inside_changed']
 seq[name]=raw;mask[name]=G
 sc[name]={'center_px_independent':list(pixel),'projection_half_open':box,'delta_native_bbox_any':seen(delta>0),'pixels_any_code_from_stock':int((delta>0).sum()),'pixels_over_six_codes_from_stock':int((delta>6).sum()),'outside_two_pixel_guard_any_diff':int((delta[~G]>0).sum()),'sha256':c['cases'][name]['image']['sha256']}
dAB=np.abs(seq['aligned']-seq['misleading']).max(axis=2); union=np.logical_or(*mask.values())
assert not (dAB[~union]>0).any()
out={'verdict':'mechanical and registration checks passed; planted route-readability failure not detected in the identity-blinded AI pair. Human signoff not attempted.', 'native_input_sha256':hd(source),'reopened_report_sha256':hd(reopen),'producer_report_sha256':hd(orig),'blender':c['blender'],'fixed_state_same_all_three':True,'fixed_instances':baseline['fixed_state']['unmodified_instance_count'],'camera':cam,'render':render,'native_threshold':baseline['threshold_rays'],'images':sc,'aligned_vs_misleading_changed_any':int((dAB>0).sum()),'outside_combined_2px_guards_any_code_delta':int((dAB[~union]>0).sum()),'limits':'Scenes are source rebuilt. This is geometry, registration and an AI still-image reaction; not a test of runtime controls, game movement, combat or human signoff.'}
print(json.dumps(out,indent=2))
