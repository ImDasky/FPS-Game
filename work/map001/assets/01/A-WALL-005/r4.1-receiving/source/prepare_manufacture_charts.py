"""Sablewick R4.1: generate real lightmap charts for each physical fired ceramic unit, not one chart per triangle.
Immutable R4 source and UV0 are untouched. Six dimensioned face islands per piece, with 3px borders;
ordinary Godot 4.8 native baked ArrayMeshes are generated offline, never on each game load."""
from pathlib import Path
import sys,json,math,shutil,hashlib
q,delta,host=map(Path,sys.argv[1:4]); d=host/'assets/map001/architecture/A-WALL-005'; po=delta/'native'
g=json.load((q/'checks/complete-native-source-geometry.json').open());l=json.load((q/'checks/first-formed-listel.json').open());planner={}
for role,units,bounds,qn,limit in [
 ('GlazedField',g['roles']['Near']['units'],'bounds_m',.028,2048),('FormedListel',l['tiers']['Near']['parts'],'true_start_end_m',.042,1024)]:
 # 440px per physical metre, enough for bake field, not a substitute for actual original 2K surface material.
 density=440;pad=3
 rows=[];rect=[]
 for i,t in enumerate(units):
  b=t[bounds];s0,s1=b[:2];y0,y1= b[2:] if len(b)==4 else (1.03,1.144)
  ful=[s1-s0,y1-y0,qn]
  row={'id':i,'bounds':[s0,s1,y0,y1],'charts':[None]*6};rows.append(row)
  for c,(w,h) in enumerate([ful[:2],ful[:2],(ful[0],qn),(ful[0],qn),(qn,ful[1]),(qn,ful[1])]):rect.append((math.ceil(w*density)+2*pad+2,math.ceil(h*density)+2*pad+2,i,c))
 shelves=[];height=0
 for w,h,i,c in sorted(rect,key=lambda r:(-r[1],-r[0],r[2],r[3])):
  for k,(y,sh,x) in enumerate(shelves):
   if x+w<=limit:break
  else:
   y=height;sh=h;x=0; k=len(shelves);shelves.append([y,sh,x]);height+=h
  shelves[k][2]=x+w
  rows[i]['charts'][c]=[x+pad+1,y+pad+1,w-2*(pad+1),h-2*(pad+1)]
 assert height<=limit,(role,height,limit)
 planner[role]={'units':rows,'island_count':len(rect),'hint':[limit,limit],'bounds_used_y':height,'density':density,'datum_q':0.,'uncropped_gutter_px':2*pad+2}
 stem='SM_URB_Sablewick'+role+'_005.obj'
 # Apply to this clean detached import only. Stage replaces just these two supplied default descriptors.
 side=q/'native'/(stem+'.import'); t=side.read_text().replace('generate_lightmap_uv2=true','generate_lightmap_uv2=false');assert t!=side.read_text(); (po/(stem+'.import')).write_text(t);(d/(stem+'.import')).write_text(t)
for side in (delta/'material').glob('*.import'):shutil.copyfile(side,d/'material'/side.name)
j=delta/'fixtures/manufacture-charts.json';j.write_text(json.dumps(planner,separators=(',',':'))+'\n');shutil.copyfile(j,host/j.name)
for s in (delta/'fixtures').glob('*.gd'):shutil.copyfile(s,host/s.name)
shutil.copyfile(delta/'source/bake_faience_uv2.gd',host/'bake_faience_uv2.gd')
shutil.copyfile(delta/'fixtures/expected-sources.json',host/'expected-sources.json')
print({k:[len(v['units']),v['island_count'],v['hint'],v['bounds_used_y']] for k,v in planner.items()})
