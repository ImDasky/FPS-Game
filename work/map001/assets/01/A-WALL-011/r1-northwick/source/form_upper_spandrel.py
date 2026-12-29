"""Northwick A-WALL-011 original upper-storey blind masonry spandrel, real projecting stringcourse and inset reveal.
Nonduplicate target absent at current 02954741 manifest READY. No new gameplay opening.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import surface_kernel as K
B,P,O=map(Path,sys.argv[1:]);K.configure(B,P,O)
roles={}
def block(m,name,x0,x1,y0,y1,z0,z1):
 K.extrude(m,name,[(y0,z0),(y1,z0),(y1,z1),(y0,z1)],x0,x1,lambda x,y,z:(x,y,z))
# True wide blind structural opening with original core backing. Keep exact attached left/right 250mm socket datums.
core=K.Mesh('PhysicalStructuralShell')
block(core,'LeftMasonryPier',0,.38,0,3,-.25,-.017);block(core,'RightMasonryPier',3.62,4,0,3,-.25,-.017)
block(core,'LowerWideBand',.38,3.62,0,1.36,-.25,-.017);block(core,'UpperWideBand',.38,3.62,2.65,3,-.25,-.017)
block(core,'WideRecessBacking',.38,3.62,1.36,2.65,-.25,-.130);roles['Core']=core.write()
# Cast stringcourse functions as separate genuinely sculpted cap; decorative module ends include visible closed return.
trim=K.Mesh('WeatheredBeltAndReveal')
K.extrude(trim,'true tapered lower stringcourse sill with physical 9mm drip underside',[(1.172,-.154),(1.172,-.039),(1.168,.006),(1.164,.036),(1.162,.055),(1.171,.059),(1.171,.068),(1.162,.071),(1.171,.093),(1.187,.105),(1.278,.098),(1.318,.085),(1.375,-.080),(1.382,-.154)],.24,3.76,lambda x,y,z:(x,y,z))
K.extrude(trim,'upper formed head return with authentic shallow projecting overhang',[(2.592,-.148),(2.592,-.033),(2.588,.006),(2.586,.016),(2.595,.022),(2.595,.031),(2.610,.044),(2.682,.041),(2.709,.021),(2.729,-.017),(2.734,-.148)],.29,3.71,lambda x,y,z:(x,y,z))
# True shaped left/right side reveal, twin separate closed cast returns along opening.
r=[(.346,-.143),(.346,.004),(.366,.021),(.394,.020),(.418,.007),(.451,-.055),(.469,-.094),(.469,-.143)]
K.extrude(trim,'physical west jamb rebate',[(z,x)for x,z in r],1.327,2.689,lambda y,z,x:(x,y,z))
K.extrude(trim,'physical east jamb rebate',[(z,4-x)for x,z in r],1.327,2.689,lambda y,z,x:(x,y,z))
roles['Trim']=trim.write()
for tier,step in [('Near',.018),('Far',.052)]:
 pl=K.Mesh('Plaster'+tier)
 for name,x0,x1,y0,y1,q,depth,gain in [('West',0,.38,0,3,0,.019,.005),('East',3.62,4,0,3,0,.019,.005),('Lower',.38,3.62,0,1.36,0,.019,.005),('Upper',.38,3.62,2.65,3,0,.019,.005),('Inner',0,4,0,3,-.25,-.013,-.003)]:
  K.patch(pl,name,x0,x1,y0,y1,q,depth,lambda x,y,z:(x,y,z),np.array([0.,0.]),K.pl,2,2,.035 if tier=='Near'else .092,gain,False,True)
 roles['Plaster'+tier]=pl.write()
 br=K.Mesh('ReliefBrick'+tier)
 K.patch(br,'actual wide recessed photographed brick strip',.435,3.565,1.356,2.65,-.083,.057,lambda x,y,z:(x,y,z),np.array([.173,.402]),K.H,2.4,1.2,step,.060,True,False)
 roles['Brick'+tier]=br.write()
# Actual generated visual faces must never be clipped by the physically deeper solid structural back.
valid=[]
for k in ['BrickNear','BrickFar']:
 f=O/roles[k]['file'];v=np.array([list(map(float,s.split()[1:]))for s in f.read_text().splitlines()if s.startswith('v ')])
 z=v[:,2];vis=z>-.1395;clear=(z[vis]+.130)*1000;assert clear.min()>2
 valid.append(dict(role=k,visible_vertices=int(vis.sum()),minimum_real_source_clearance_mm=float(clear.min()),depth_range_mm=[float(-z[vis].max()*1000),float(-z[vis].min()*1000)]))
r={'asset':'A-WALL-011','name':'Northwick upper masonry spandrel','nominal_grid_m':[4,3,.25],'true_structural_back_z_m':-.130,'nominal_visual_brick_z_m':-.083,'recess_bounds_x_y_m':[.38,3.62,1.36,2.65],'actual_visible_scan_clearance':valid,'scope':'Upper-storey distinct architectural broad blind spandrel, true shaped belt stringcourse and stepped side returns. No new window/door or gameplay opening. Native real actual concave structural shell, decorative source relief not gameplay collision. +Y metre, +Z outside; exact 250mm mating convention, original Ridgemere phase data. Shared previously verified raw 16-bit brick and plaster source capture and cast concrete PBR.','roles':roles}
(O/'source-dimensions.json').write_text(json.dumps(r,indent=2)+'\n');print([(k,v['triangles'])for k,v in roles.items()],valid)
