"""A-WINDOW_FRAME-004 Ashford: original 2m wide ×.50m fixed high three-pane architectural transom.
Actual stepped drain-profile and physically seated fixed glazing. Distinct from prior hopper and paired casements.
Purely static fictional game architecture, no new opening mechanic."""
import sys,json
from pathlib import Path
import profile_kernel as K
O=Path(sys.argv[1]);K.configure(O)
roles={}
# A true single formed jamb around the nominal 2m × .5m mounting socket, low 34mm visible flange.
outer=[(.001,-.048),(.003,-.044),(.028,-.044),(.031,-.047),(.031,-.087),(.039,-.087),(.042,-.090),(.042,-.112),(.032,-.112),(.032,-.167),(.027,-.176),(.003,-.176),(.001,-.173),(.001,-.170),(.025,-.170),(.029,-.165),(.029,-.109),(.039,-.109),(.039,-.092),(.036,-.090),(.028,-.090),(.028,-.049),(.003,-.047)]
m=K.Mesh('OuterSteppedFrame');K.sweep(m,'continuous formed high transom jamb',1,.25,1.,.25,outer,.0025);roles['Outer']=m.write()
m=K.Mesh('OuterMountingSeal');K.sweep(m,'actual elastomer outer mount seal',1,.25,1,.25,[(.0003,-.093),(.004,-.090),(.008,-.091),(.010,-.097),(.010,-.111),(.005,-.114),(.001,-.112),(.0003,-.106)],.0015);roles['OuterSeal']=m.write()
# True T-rebated continuous mullion sections retain independent small pane boundaries. Clear spans intentionally unequal.
m=K.Mesh('TwinFixedMullions');centers=[.587,1.413]
profile=[(-.023,-.050),(-.019,-.046),(.019,-.046),(.023,-.050),(.023,-.088),(.030,-.088),(.030,-.111),(.024,-.111),(.024,-.164),(.019,-.171),(-.019,-.171),(-.024,-.164),(-.024,-.111),(-.030,-.111),(-.030,-.088),(-.023,-.088)]
for i,c in enumerate(centers):K.prism(m,'fixed T-rebate mullion '+str(i+1),1,.029,.471,[(z,c+x)for x,z in profile])
roles['Mullions']=m.write()
# Actual fixed glazing stops are not movable sash leafs. Three registered independently swappable glass pieces.
panes=[(.043,.557),(.617,1.383),(1.443,1.957)];m=K.Mesh('FixedGlazingStops');seals=K.Mesh('GlazingCompressionRings')
for i,(l,r) in enumerate(panes):
 c=(l+r)/2;hx=(r-l)/2;hy=.207
 # Inner stop flange lies physically across glass edge with separate gasket pocket. Closed formed section.
 K.sweep(m,'inner pressure stop '+str(i+1),c,.25,hx,hy,[(.002,-.096),(.004,-.092),(.016,-.092),(.019,-.096),(.019,-.103),(.014,-.106),(.014,-.127),(.010,-.132),(.003,-.132),(.002,-.130),(.002,-.126),(.009,-.126),(.011,-.103),(.015,-.101),(.015,-.096),(.004,-.095)],.002)
 K.sweep(seals,'sealed actual glass pocket '+str(i+1),c,.25,hx,hy,[(.010,-.099),(.016,-.098),(.019,-.101),(.019,-.109),(.016,-.112),(.010,-.110)],.0015)
 g=K.Mesh('GlassPane'+str(i+1));K.slab(g,'separate fixed replacement display pane '+str(i+1),l+.013,r-.013,.043+.013,.457-.013,-.109,-.103,.0015);roles['Glass'+str(i+1)]=g.write()
roles['Stops']=m.write();roles['GlassSeals']=seals.write()
# Separate real formed top rain cap and bottom weather bar. Profile continuity, visible undershadow and bevel.
m=K.Mesh('FormedWeatherCap')
K.prism(m,'top continuous hood with formed lower lip',0,.001,1.999,[(.471,-.109),(.471,-.048),(.477,-.022),(.483,.009),(.487,.013),(.490,.010),(.490,.004),(.487,-.001),(.487,-.026),(.499,-.107),(.496,-.110)])
K.prism(m,'lower sloping weather bar',0,.010,1.990,[(.004,-.12),(.004,-.048),(.003,-.021),(.006,.006),(.012,.013),(.018,.011),(.024,-.048),(.025,-.120)])
roles['WeatherCap']=m.write()
# Actual small low-poly formed decorative end stops under the first and last pane, not functional exterior equipment.
m=K.Mesh('BottomCovers')
for i,x in enumerate([.223,1.,1.777]):
 K.prism(m,'tiny formed bottom lip cover '+str(i),0,x-.023,x+.023,[(.012,-.032),(.015,-.022),(.021,-.014),(.033,-.014),(.033,-.017),(.024,-.017),(.018,-.025),(.015,-.033)])
roles['LowerCovers']=m.write()
# Real closed receiving opening in 2m wall; diagnostic only, not a separate inventory wall. Transom socket local y0..0.5 at world 2.2..2.7.
m=K.Mesh('DiagnosticUpperWall')
def box(name,l,r,b,t):K.slab(m,name,l,r,b,t,-.25,0,.0003)
box('west solid socket surround',-.45,0,-2.2,.8);box('east solid socket surround',2,2.45,-2.2,.8)
box('lower solid wall',0,2,-2.2,0);box('upper solid bridge',0,2,.5,.8);roles['Receiver']=m.write()
r={'asset':'A-WINDOW_FRAME-004','name':'Ashford high fixed three-pane architectural transom','socket_m':[2,.5],'wall_fixture_transom_height_m':2.2,'real_glass_thickness_m':.006,'pane_bounds_m':panes,'actual_glass_gap_offset_m':.013,'mullion_centers_m':centers,'scope':'Original fixed decorative clerestory, no game opening, no door/casement or mechanism. Actual independent compression seals and separate fixed panes. Shared original frame powder/seal and A-WALL-006 static slightly iron-tinted glass. Separate test receiver not production wall or map change.','roles':roles}
(O/'source-dimensions.json').write_text(json.dumps(r,indent=2)+'\n');print([(k,v['triangles'])for k,v in roles.items()])
