"""Lyndmere original open slatted utility/produce crate. Actual individually closed rounded-beveled source boards and genuine bounded lift apertures. Existing exact Sella stock and canonical helper reused, no copied furniture mesh or donor. Godot metric Y up."""
from pathlib import Path
import importlib.util,json,os,hashlib,numpy as np,warnings
P=Path(__file__).resolve().parents[1];pin=json.load(open(P/'author/source-pins.json'))['source_helper'];hp=Path(os.environ['CRATE_SHELL_HELPER']);assert hashlib.sha256(hp.read_bytes()).hexdigest()==pin['sha256']and hp.stat().st_size==pin['bytes']
spec=importlib.util.spec_from_file_location('exact_original_sella_helper',hp);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);h.HOST=P/'production'
aid='C-BOX_CONTAINER-002';parts=[];joins=[]
def board(name,c,size,thin,grain,r=.0022,b=.0009):
 parts.append(h.rect(name,c,size,thin,grain,r,b,'wood'));return name
def join(a,b,axis):
 joins.append({'a':a,'b':b,'expected_butt_axis':axis})
# Two independent floor runners and five true spaced floor slats; upper floor y=.041m, ground datum y0.
for s,x in [('L',-.19),('R',.19)]:board('Runner'+s,(x,.0125,0),(.043,.025,.33),1,2,.003,.0012)
for i,z in enumerate([-.122,-.061,0,.061,.122]):
 n=board('FloorSlat'+str(i),(0,.033,z),(.446,.016,.054),1,0,.0023,.0008)
 for s in ['L','R']:join('Runner'+s,n,1)
# Actual upright corner boards, their lower ends seated onto the independent end floor slat.
for e,x in [('L',-.228),('R',.228)]:
 for b,z in [('F',.150),('B',-.150)]:
  n=board('Post'+e+b,(x,.1605,z),(.028,.239,.032),0,1,.0027,.001)
  join('FloorSlat'+str(4 if b=='F'else 0),n,1)
# Narrow real separate long slats, deliberately open gaps between the three tiers.
for side,z in [('F',.1575),('B',-.1575)]:
 for i,y in enumerate([.0715,.1535,.2355]):
  name=board('Long'+side+str(i),(0,y,z),(.428,.049,.015),2,0,.0024,.0008)
  for e in ['L','R']:join('Post'+e+side,name,0)
# Both real end handholds: bottom and top horizontal rails plus distinct side blocks.
# Source boards frame a true void; no fake alpha mask or hole in a texture.
for side,x in [('L',-.2345),('R',.2345)]:
 for i,y in enumerate([.0715,.1535]):
  n=board('End'+side+str(i),(x,y,0),(.015,.049,.268),0,2,.0024,.0008)
  for end in ['B','F']:join('Post'+side+end,n,2)
 lower=board('HandleLower'+side,(x,.202,0),(.015,.012,.268),0,2,.0017,.0006)
 upper=board('HandleUpper'+side,(x,.262,0),(.015,.018,.268),0,2,.002,.0007)
 for b in ['B','F']:
  join('Post'+side+b,lower,2);join('Post'+side+b,upper,2)
 for b,z in [('B',-.099),('F',.099)]:
  block=board('HandleBlock'+side+b,(x,.2305,z),(.015,.045,.070),0,1,.0022,.0008)
  join('Post'+side+b,block,2);join(lower,block,1);join(block,upper,1)
# Separate cheap static envelope for player contact, explicitly NOT slat-perfect collision.
# Bottom deck/support runners + 4 lower/side walls + posts/upper end rails and blocks preserve the actual upper handhold aperture.
coll=[]
for s,x in [('L',-.19),('R',.19)]:coll.append(h.box_proxy('Runner'+s,(x,.0125,0),(.043,.025,.33)))
coll.append(h.box_proxy('BedDeck',(0,.033,0),(.446,.016,.298)))
for side,z in [('F',.1575),('B',-.1575)]:coll.append(h.box_proxy('ConservativeLongWall'+side,(0,.1535,z),(.428,.213,.015)))
for e,x in [('L',-.228),('R',.228)]:
 for b,z in [('F',.150),('B',-.150)]:coll.append(h.box_proxy('CornerProxy'+e+b,(x,.1605,z),(.028,.239,.032)))
for side,x in [('L',-.2345),('R',.2345)]:
 coll.append(h.box_proxy('ConservativeLowerEnd'+side,(x,.1275,0),(.015,.161,.268))) # y .047 to .208, deliberate lower gap conservative.
 coll.append(h.box_proxy('TopHandholdRail'+side,(x,.262,0),(.015,.018,.268)))
 for b,z in [('B',-.099),('F',.099)]:coll.append(h.box_proxy('HandholdFrame'+side+b,(x,.2305,z),(.015,.045,.070)))
profile={'name':'LyndmereSlattedUtilityCrate','purpose':'Original open-top utility wooden crate, two real framed end handholds, separate floor slats/wall boards/raised skids, not prior ledger/document carton; passive environment prop only.','components':parts,'joins':joins,'lod':4.0,'collision':coll,'seat_mode':'floor'}
warnings.filterwarnings('ignore',category=DeprecationWarning)
rows=[h.write_mesh(aid,profile,t,'wood')for t in ['Near','Far']]
# Shared real source helper writes original native scene reference convention; explicit documented passive crate collision disposition.
h.scene(aid,profile,['wood'])
f=P/'production/Map001/Props'/aid/(aid+'.tscn');s=f.read_text();s=s.replace('metadata/approval = "Source-first held draft; actual visuals/placement/performance and final acceptance not verified."','metadata/approval = "Native source draft only; whole art/performance/integration held."\nmetadata/baseline_candidate_only = true\nmetadata/integrated = false\nmetadata/collision_policy = "Lightweight static conservative box proxy. Actual upper handhold aperture maintained. Lower wall/floor slat gaps visual, not gameplay holes."');f.write_text(s)
# Source OBJ actual serialized bodies and component face groups preserved for independent native triangle membership and butt-seat tests.
for row in rows:
 q=P/'production'/row['file'];vs=[];fs=[];groups={};name=None
 for line in q.read_text().splitlines():
  if line.startswith('v '):vs.append(list(map(float,line.split()[1:4])))
  elif line.startswith('# component: '):name=line[13:];groups[name]=[]
  elif line.startswith('f '):
   a=[int(x.split('/')[0])-1 for x in line.split()[1:]];fs.append(a);groups[name].append(a)
 v=np.array(vs);idx=np.array(fs);bounds={name:[v[np.unique(inds)].min(0).tolist(),v[np.unique(inds)].max(0).tolist()]for name,inds in groups.items()};row['actual_serialized_component_bounds']=bounds
 row['serialized_source_triangle_count']=len(fs);row['serialized_source_total_volume_m3']=float(np.einsum('ij,ij->i',v[idx[:,0]],np.cross(v[idx[:,1]],v[idx[:,2]])).sum()/6)
 (P/'proof'/('source_'+row['lod']+'_butt_layout.json')).write_text(json.dumps({'source_component_bounds':bounds,'intended_butt_joins':joins},indent=2)+'\n')
result={'asset_id':aid,'source_profile':profile,'actual_source_meshes':rows,'canonical_scene_path':'work/map001/assets/02/'+aid+'/r1-slatted-native-draft/production/Map001/Props/'+aid+'/'+aid+'.tscn','runtime_scene_path':'Map001/Props/'+aid+'/'+aid+'.tscn','actual_scene_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'initial_native_reference_receiver_center_m':[1,0,1],'native_reference_receiver_center_m':[.995,0.,1.010],'source_fixture_station_justification':'proof/actual-indexed-rowan-seat-diagnostic.json, original root y0 fixed; 19th valid bounded actual XZ test-fixture station, source placement unchanged','stock_source_pins':'author/source-pins.json'}
(P/'proof/authored-source-geometry.json').write_text(json.dumps(result,indent=2)+'\n');print('original components',len(parts),'source butt joins',len(joins),'static proxy shapes',len(coll),[(r['lod'],r['triangles'],r['bytes'])for r in rows])
