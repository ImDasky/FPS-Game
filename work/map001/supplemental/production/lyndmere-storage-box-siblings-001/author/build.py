"""Two genuinely distinct original passive tabletop wood storage pieces. Exact shared Sella bevel/grain helper, no new donor, not copied prior crate shape. Closed fitted case and separate shallow open unequal-cavity desk organizer."""
from pathlib import Path
import json,hashlib,os,importlib.util,numpy as np,warnings
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';pin=json.load(open(P/'author/source-pins.json'));hp=Path(os.environ['BOX_SHELL_HELPER']);b=hp.read_bytes();assert len(b)==pin['shared_helper']['bytes']and hashlib.sha256(b).hexdigest()==pin['shared_helper']['sha256']
spec=importlib.util.spec_from_file_location('exact_original_sella_shared_helper',hp);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def mk(name,c,size,axis,grain,r=.0022,be=.0008):return h.rect(name,c,size,axis,grain,r,be,'wood')
def init(name,purpose,lod):
 return {'name':name,'purpose':purpose,'components':[],'joins':[],'collision':[],'lod':lod,'seat_mode':'tabletop original source; local bottom datum 0'}
def board(p,name,c,size,axis,grain,r=.0022,b=.0008):
 p['components'].append(mk(name,c,size,axis,grain,r,b));return name
def join(p,a,b,axis):p['joins'].append({'a':a,'b':b,'expected_butt_axis':axis})
def bx(p,name,c,size):p['collision'].append(h.box_proxy(name,c,size))
# Closed archival fitted top. Actual independent lower casing and top support cleats;
# outer wall top .148, lid bottom .150, inward cleats close behind 2mm exterior seam.
c=init('BriarholtClosedArchiveCase','Original continuous solid-wall flat-bottom archival wooden case, independent fitted overhanging lid with actually recessed perimeter seam, inner support cleats and two shallow lid battens; passive decorative no lock, hinge mechanism, operation or gameplay.',3.8)
board(c,'Bottom',(0,.009,0),(.424,.018,.266),1,0,.003,.0010)
for side,x in [('L',-.203),('R',.203)]:
 n=board(c,'Wall'+side,(x,.083,0),(.018,.130,.266),0,2,.0026,.001);join(c,'Bottom',n,1)
for side,z in [('F',.124),('B',-.124)]:
 n=board(c,'Wall'+side,(0,.083,z),(.388,.130,.018),2,0,.0026,.001);join(c,'Bottom',n,1)
 for a in ['L','R']:join(c,'Wall'+a,n,0)
for side,x in [('L',-.1865),('R',.1865)]:
 n=board(c,'LidSupport'+side,(x,.144,0),(.015,.012,.230),1,2,.0017,.0006);join(c,'Wall'+side,n,0)
for side,z in [('F',.1085),('B',-.1085)]:
 n=board(c,'LidSupport'+side,(0,.144,z),(.358,.012,.013),1,0,.0015,.0006);join(c,'Wall'+side,n,2)
 for a in ['L','R']:join(c,'LidSupport'+a,n,0)
board(c,'FittedLid',(0,.159,0),(.440,.018,.282),1,0,.0035,.0011)
for s in ['L','R','F','B']:join(c,'LidSupport'+s,'FittedLid',1)
for s,x in [('L',-.145),('R',.145)]:
 n=board(c,'LidBatten'+s,(x,.172,0),(.026,.008,.236),1,2,.0018,.00055);join(c,'FittedLid',n,1)
board(c,'ProudFrontGripLip',(0,.159,.145),(.126,.010,.008),2,0,.0018,.0006);join(c,'FittedLid','ProudFrontGripLip',2)
bx(c,'CaseEnvelope',(0,.074,0),(.424,.148,.266));bx(c,'FittedLidEnvelope',(0,.159,0),(.440,.018,.282))
for s,x in [('L',-.145),('R',.145)]:bx(c,'Batten'+s,(x,.172,0),(.026,.008,.236))
bx(c,'GripLip',(0,.159,.145),(.126,.010,.008))
# Shallow open organizer with genuine three unequal cavity openings and a front
# notch, independent side/back/base and unequal interior cross dividers.
o=init('CairnfordThreeBayOrganizer','Original shallow wooden open three-unequal-compartment shop/desk organizer with solid bottom, real front scoop/notch and two genuine interior partitions; not document wire rack, slatted utility crate or enclosed case; passive decor.',3.2)
board(o,'Base',(0,.008,0),(.340,.016,.245),1,0,.0028,.0008)
for s,x in [('L',-.162),('R',.162)]:
 n=board(o,'Wall'+s,(x,.050,0),(.016,.068,.245),0,2,.0026,.0008);join(o,'Base',n,1)
board(o,'RearWall',(0,.050,-.1145),(.308,.068,.016),2,0,.0026,.0008);join(o,'Base','RearWall',1)
for s in ['L','R']:join(o,'Wall'+s,'RearWall',0)
board(o,'FrontLowRail',(0,.0275,.1145),(.308,.023,.016),2,0,.002,.0007);join(o,'Base','FrontLowRail',1)
for s,x in [('L',-.0995),('R',.0995)]:
 join(o,'Wall'+s,'FrontLowRail',0);n=board(o,'FrontUpper'+s,(x,.0615,.1145),(.109,.045,.016),2,0,.0022,.0008);join(o,'FrontLowRail',n,1);join(o,'Wall'+s,n,0)
board(o,'LongDivider',(.061,.044,0),(.010,.056,.213),0,2,.0017,.00055);join(o,'Base','LongDivider',1);join(o,'RearWall','LongDivider',2);join(o,'FrontLowRail','LongDivider',2);join(o,'FrontUpperR','LongDivider',2)
board(o,'ShortRightDivider',(.110,.044,.014),(.088,.056,.010),2,0,.0017,.00055);join(o,'Base','ShortRightDivider',1);join(o,'LongDivider','ShortRightDivider',0);join(o,'WallR','ShortRightDivider',0)
for x in o['components']:bx(o,x['name']+'Proxy',x['center'],x['size'])
rows=[];warnings.filterwarnings('ignore',category=DeprecationWarning)
for aid,p in [('C-BOX_CONTAINER-003',c),('C-BOX_CONTAINER-004',o)]:
 dest=assets/'02'/aid/'r1-storage-native-draft';h.HOST=dest/'production';h.HOST.mkdir(parents=True,exist_ok=True);(dest/'author').mkdir(exist_ok=True);(dest/'proof').mkdir(exist_ok=True)
 rs=[h.write_mesh(aid,p,t,'wood')for t in ['Near','Far']];h.scene(aid,p,['wood'])
 f=dest/'production/Map001/Props'/aid/(aid+'.tscn');s=f.read_text().replace('metadata/approval = "Source-first held draft; actual visuals/placement/performance and final acceptance not verified."','metadata/approval = "Native source draft only; whole art, performance and integration held."\nmetadata/baseline_candidate_only = true\nmetadata/integrated = false\nmetadata/collision_policy = "'+('Static conservative closed case body/lid envelope; no operational lock or hinge.'if aid.endswith('003')else 'Separate static proxy panel boxes preserve original open cavities, front notch and interior dividers; no gameplay interaction.')+'"');f.write_text(s)
 for r in rs:
  q=dest/'production'/r['file'];vs=[];faces=[];groups={};name=None
  for line in q.read_text().splitlines():
   if line.startswith('v '):vs.append(list(map(float,line.split()[1:4])))
   elif line.startswith('# component: '):name=line[13:];groups[name]=[]
   elif line.startswith('f '):
    a=[int(x.split('/')[0])-1 for x in line.split()[1:]];faces.append(a);groups[name].append(a)
  V=np.array(vs);F=np.array(faces);r['actual_serialized_component_bounds']={g:[V[np.unique(fs)].min(0).tolist(),V[np.unique(fs)].max(0).tolist()]for g,fs in groups.items()};r['actual_serialized_complete_bounds']=[V.min(0).tolist(),V.max(0).tolist()]
  r['serialized_source_triangle_count']=len(faces);r['serialized_source_total_volume_m3']=float(np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()/6)
 q={'asset_id':aid,'source_profile':p,'actual_source_meshes':rs,'runtime_scene_path':'Map001/Props/'+aid+'/'+aid+'.tscn','canonical_scene_path':'work/map001/assets/02/'+aid+'/r1-storage-native-draft/production/Map001/Props/'+aid+'/'+aid+'.tscn','actual_scene_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'source_proxy_detail':'Closed case no operational mechanism; open organizer no hidden fill. Actual separate source-native board joint and aperture gates downstream.','receiver_source':'Exact original Linton C-TABLE-006 tabletop native visual and actual original static collision; local base grade 0, fixture on native measured original table top.'}
 (dest/'author/layout.json').write_text(json.dumps(q,indent=2)+'\n');rows.append(q);print(aid,len(p['components']),len(p['joins']),len(p['collision']),[(r['lod'],r['triangles'],r['bytes'])for r in rs],flush=True)
(P/'proof/authored-two-storage-box-source.json').write_text(json.dumps({'scope':'Two independent original passive tabletop asset candidates, shared canonical exact source profile helper, source stock, and actual original receiver. No final visual or game integration claim.','assets':rows},indent=2)+'\n')
