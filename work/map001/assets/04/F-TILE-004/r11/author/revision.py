"""Bounded revision of the original Farthill cove-tile fragment. Keep parent R1 files and exact registered licensable shared source. `python3 revision.py build|verify|lod`; Blender --python revision.py -- render [views]."""
from pathlib import Path
import hashlib,json,sys
p=Path(__file__).resolve().parents[1];base=p.parent/'r1';pins=json.load(open(p/'author/base-pins.json'))
for n,h in pins.items():assert hashlib.sha256((base/'author'/n).read_bytes()).hexdigest()==h,n
mode=sys.argv[sys.argv.index('--')+1]if '--'in sys.argv else sys.argv[1];name={'build':'build.py','verify':'verify.py','lod':'lod_projection.py','render':'render.py','render-compact':'render.py'}[mode];s=(base/'author'/name).read_text()
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
if mode=='build':
 patch("P/'author/source-pins.json'","P.parent/'r1/author/source-pins.json'")
 patch('[-.071,-.070,-.067,-.069,-.064,-.068,-.057,-.061,-.052,-.056,-.046,-.049,-.041,-.044,-.036,-.038,-.029]','[-.071,-.070,-.069,-.068,-.065,-.064,-.061,-.060,-.058,-.056,-.051,-.042,-.045,-.043,-.039,-.031,-.031]')
 patch('[.068,.067,.062,.063,.057,.060,.052,.056,.045,.050,.040,.043,.031,.035,.030,.024,.028]','[.068,.067,.065,.065,.065,.062,.061,.060,.050,.049,.048,.046,.045,.043,.032,.032,.026]')
 patch('x+=(.0009 if u<.5 else -.0009)*math.sin(math.pi*layer)*(.30+.70*abs(math.sin(3.7+9*t)))','''x+=(.00065 if u<.5 else -.00065)*math.sin(math.pi*layer)*(.30+.70*abs(math.sin(3.7+9*t)))
  if u<.0001 or u>.9999:
   # Actual licensed source photo height at decoratively fractured side charts, artist-set 1.1mm amplitude; directional micro-facets across actual material thickness; preserve native primary front and rear surfaces.
   grain=photo((.14 if u<.5 else .61)+.28*layer,t)/.00050
   x+=(1 if u<.5 else -1)*.0011*grain*math.sin(math.pi*layer)*min(1.,t*10,(1-t)*10)''')
 patch('return np.array([x,yz[0],yz[1]])','''# Upper irregular chipped fire-clay edge has two separate localized corner spalls and actual fractured material contour; original formed toe remains.
 if t>.88:
  loss=.0022*max(0.,1-abs((u-.20)/.12))+.0033*max(0.,1-abs((u-.79)/.12))
  yz[0]-=loss*((t-.88)/.12)**2
 return np.array([x,yz[0],yz[1]])''')
if mode=='verify':
 patch("p/'author/source-pins.json'","p.parent/'r1/author/source-pins.json'");patch("p/'author/receiver-pins.json'","p.parent/'r1/author/receiver-pins.json'");patch('/04/F-TILE-004/r1/production','/04/F-TILE-004/r11/production');patch("shutil.copyfile(p/'author/verify.gd',root/'verify.gd')","shutil.copyfile(p.parent/'r1/author/verify.gd',root/'verify.gd')")
if mode in ('render','render-compact'):
 patch("P/'author/source-pins.json'","P.parent/'r1/author/source-pins.json'");assert s.count("P/'author/receiver-pins.json'")==2;s=s.replace("P/'author/receiver-pins.json'","P.parent/'r1/author/receiver-pins.json'")
 patch('clipped=mix(main,(.37,.146,.066,1),.54)','clipped=mix(mix(main,(.12,.041,.018,1),.20),main,sub(t,1,mathnode(t,\'GREATER_THAN\',uu,.245)))')
 patch('add(t,.86,mul(t,.10,sep.outputs[\'Green\']))','add(t,.68,mul(t,.25,sep.outputs[\'Green\']))');patch('mul(t,edge,.06)','mul(t,edge,-.12)')
 if mode=='render-compact':patch('s.render.resolution_x=780;s.render.resolution_y=550','s.render.resolution_x=610;s.render.resolution_y=430');patch('s.render.image_settings.quality=88','s.render.image_settings.quality=81');patch('[780,550]','[610,430]')
exec(compile(s,str(base/'author'/name),'exec'),{'__name__':'__main__','__file__':str(p/'author'/name)})
