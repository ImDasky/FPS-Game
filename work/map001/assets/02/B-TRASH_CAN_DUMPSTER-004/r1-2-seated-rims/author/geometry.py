import math,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from closed_mesh import Part,contour,translate_box_levels,axial
R=Path(__file__).resolve().parents[1]; P=R/'production'; A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-004'; O=R/'proof'
# All source in metres, +Y up, front +Z.
def loft(name,role,c,profile,n,closed=False):
    return translate_box_levels(name,role,c,profile,1 if n==2 else 3,n).seal([],False) if not closed else ring(name,role,c,profile,n)
def ring(name,role,c,profile,n):
    p=Part(name,role);x0,y0,z0=c
    rr=[]
    for y,w,d,r in profile:
        q=[]
        direction=1 if x0>0 else -1
        # Only the outside half of each top rim reaches the continuous enclosure's outer return.
        # Preserve the mouth exactly and the existing separate central seam.
        outward=.0195*min(1.,max(0.,(w-.153)/(.1806-.153))) if 'Raised_Folded_Rim' in name else 0.
        for x,z in contour(w,d,r,2 if n>2 else 1,n):
            xx=x+direction*outward*max(0.,direction*x/w)**.8
            q.append((x0+xx,y0+y,z0+z))
        rr.append(p.ring(q))
    return p.seal(rr,True)
def block(name,role,c,y0,y1,w,d,r,n,edge=.0014):
    return loft(name,role,c,[(y0,0,0,0),(y0,w-edge,d-edge,max(.0007,r-edge)),(y0+edge,w,d,r),(y1-edge,w,d,r),(y1,w-edge,d-edge,max(.0007,r-edge)),(y1,0,0,0)],n)
def panel(name,role,c,w,h,d,n):
    # compact vertical plaque, physically chamfered edges
    pp=Part(name,role);x0,y0,z0=c
    pro=[(-d/2,0,0,0),(-d/2,w-.0008,h-.0008,.003),(-d/2+.0008,w,h,.004),(d/2-.0008,w,h,.004),(d/2,w-.0008,h-.0008,.003),(d/2,0,0,0)]
    return pp.seal([pp.ring([(x0+x,y0+y,z0+z)for x,y in contour(wi,hi,rad,1,n)]) if wi else [pp.vtx((x0,y0,z0+z))] for z,wi,hi,rad in pro])
def box_shell(name,role,c,bottom,top,w,d,r,thick,n,flare=.006):
    # Continuous signed sheet shell: wall thickness and recessed internal floor, no phantom bottom.
    p=Part(name,role);x0,y0,z0=c
    levels=[(bottom,0,0,0),(bottom,w-flare-.003,d-flare-.003,r-.003),(bottom+.003,w-flare,d-flare,r),(top-.012,w-.001,d-.001,r),(top-.004,w,d,r),(top,w-.003,d-.003,r-.002),(top,w-thick,d-thick,r-.003),(top-.004,w-thick,d-thick,r-.003),(bottom+.020,w-flare-thick,d-flare-thick,r-.004),(bottom+.013,w-flare-thick-.003,d-flare-thick-.003,r-.005),(bottom+.013,0,0,0)]
    rr=[p.ring([(x0+x,y0+y,z0+z)for x,z in contour(wi,di,rad,3 if n>2 else 1,n)]) if wi else [p.vtx((x0,y0+y,z0))]for y,wi,di,rad in levels]
    return p.seal(rr)
def make(tier):
    near=tier=='Near';n=5 if near else 2;rad=24 if near else 12;parts=[]
    # Raised four foot pads; real seam separating charcoal kick plinth from powder-coated outer monocoque.
    for i,x in enumerate((-.30,.30)):
      for j,z in enumerate((-.116,.116)):
       parts.append(block(f'LoadBearing_Foot_Sole_{i}{j}','rubber',(x,0,z),0,.017,.044,.041,.010,n,.002))
    parts.append(block('Folded_Floating_Kick_Base','kick',(0,0,0),.012,.086,.345,.163,.028,n,.003))
    parts.append(block('Common_Internal_Load_Shelf','zinc',(0,0,0),.081,.104,.354,.172,.019,n,.002))
    parts.append(box_shell('Powder_Coated_Continuous_Formed_Shell','body',(0,0,0),.099,.752,.380,.200,.031,.004,n,.007))
    # Internal metal frame divides apertures and physically carries both top rims; ends overlap the perimeter.
    parts.append(block('Central_Returned_Rim_Crossmember','zinc',(0,0,0),.719,.752,.017,.197,.006,n,.002))
    # True two hole rims: folded outer lip / rounded down inner throat. Rim centers offset to create touching common center.
    for i,c in enumerate((-.181,.181)):
      key=('Paper','Mixed')[i];center=(c,0,0)
      parts.append(ring(key+'_Raised_Folded_Rim','zinc',center,[
        (.732,.176,.198,.026),(.744,.1806,.203,.029),(.754,.1806,.203,.029),(.759,.1776,.200,.027),
        (.759,.149,.156,.023),(.756,.145,.152,.021),(.731,.145,.152,.021),(.725,.148,.155,.023),
        (.725,.153,.160,.024),(.734,.153,.160,.024),(.746,.176,.191,.026)],n))
      # Removable liners deliberately true empty volumes; top seated under the return, 0.5-0.6m deep.
      parts.append(box_shell(key+'_Recessed_Deep_Removable_Liner','rubber',center,.108,.733,.151,.159,.025,.0055,n,.011))
      # Actual folded rigid front-access covers; responsible subtle shape break and visible perimeter seams.
      parts.append(panel(key+'_Removable_Front_Access_Panel','body',(c,.416,.1988),.168,.282,.010,n))
      # Front badges move out onto the real pressed service panel.
      parts.append(panel(key+'_Etched_Badge_Metal_Rim','zinc',(c,.635,.205),.106,.042,.008,n))
      parts.append(panel(key+'_Raised_Original_Label_Face',key.lower(),(c,.635,.210),.092,.038,.003,n))
      # Two small flush visible corner fasteners on badge rim, with authentic signed round heads.
      for j,x in enumerate((c-.098,c+.098)):
        parts.append(axial(key+'_Badge_Captive_Head_'+str(j),'zinc',(x,.635,.208),(0,0,1),[(0,0),(0,.003),(.002,.003),(.0027,.0024),(.0027,0)],12 if near else 6))
    # Rear upper service seam / reinforcing pull strip physically connected to shell
    parts.append(panel('Rear_Folded_Service_Strip','body',(0,.696,-.198),.326,.015,.009,n))
    for x in (-.27,-.09,.09,.27):
       parts.append(axial('Rear_Recessed_Hardware_'+str(x),'zinc',(x,.696,-.202),(0,0,-1),[(0,0),(0,.004),(.002,.004),(.003,.0031),(.003,0)],10 if near else 6))
    # Side returns protect the bottom exposed panel edge, no ornamental arbitrary noise.
    parts.append(block('Lower_Continuous_Wall_Return_Skirt','kick',(0,0,0),.086,.111,.374,.194,.026,n,.002))
    return parts
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original Wexford Hall sorting station geometry; metres, Y-up, front +Z']
   for p in parts:
    v,f,fn,vn,meta=p.compute();stats[tier].append(meta);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q) for q in v];lines+=['vn %.7f %.7f %.7f'%tuple(q) for q in vn]
    normalstart=ni;ni+=len(v)
    for ff,nn in zip(f,fn):
     if role in ('paper','mixed'):
      c=-.181 if role=='paper'else .181;uv=np.stack(((v[ff,0]-c+.092)/.184,(v[ff,1]-.635+.038)/.076),axis=1)
     else:
      axis=np.argmax(np.abs(nn));uv=v[ff][:,[(2,1),(0,2),(0,1)][axis]]/(.42 if role!='rubber'else .28)
     lines+=['vt %.6f %.6f'%tuple(q) for q in uv]
     # The manufactured label, service door and metal plaque each have a truly flat cap.
     # Export independent face normals for the planar regions, preserving rounded edge normals.
     flat=(any(tag in p.name for tag in ['Removable_Front_Access_Panel','Raised_Original_Label_Face','Etched_Badge_Metal_Rim']) and abs(nn[2])>.999999)
     if flat:
      lines.append('vn %.7f %.7f %.7f'%tuple(nn));ni+=1
     lines+=['f '+' '.join('%d/%d/%d'%(vi+int(j)+1,ti+k+1,ni if flat else normalstart+int(j)+1)for k,j in enumerate(ff))];ti+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Wexford_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n')
 print([(t,len(x),sum(p['triangles'] for p in x))for t,x in stats.items()])
if __name__=='__main__':write()
