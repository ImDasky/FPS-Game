"""Identify exact original stock mortar-joint vs candidate lateral step; preserve initial failed expectation, not a geometry change."""
from pathlib import Path
import math,sys,json,hashlib,struct,ast,numpy as np
root,a=map(lambda p:Path(p).resolve(),sys.argv[1:3]);pins=json.loads((a/'production/existing-source-pins.json').read_text())['existing_input_pins'];g=root/'source/D-GRATE-003/r1-glenwick/tests/prove_glenwick_actual_source.py';assert hashlib.sha256(g.read_bytes()).hexdigest()=='a79332362ec56e13f9154326a73433fced14d86b08cfc0180b3324363c4f3ee4';m=ast.parse(g.read_text());exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),str(g),'exec'))
def data(n):
 p=root/pins[n]['relative_source'];assert hashlib.sha256(p.read_bytes()).hexdigest()==pins[n]['sha256'];return read(p)
def mesh(n):return np.concatenate([tri(v)for v in data(n).values()])
out={}
for tier in ['Near','Far']:
 curb=mesh('D-CURB-001-'+tier+'.glb');road=mesh('D-ROAD-001-'+tier+'.glb');ct=top(curb);rt=top(road);profiles=[]
 for zz in [-2.010,-2.006,-2.004,-2.003,-2.002,-2.001,-2.,-1.999,-1.998,-1.997,-1.996,-1.994,-1.990]:
  xvals=[.0002,.01,.03,.10,.1998];profiles.append({'z':zz,'actual_original_curb_height_mm':[round(ct((x,zz))*1000,5)for x in xvals],'original_stock_road_near_right_boundary_height_mm':round(rt((7.9998,zz))*1000,5)})
 j=profiles[6];out[tier]={'actual_original_same_z_mortar_ground_height_mm':j['actual_original_curb_height_mm'],'profiles':profiles,'x_positions':xvals,'source_curb_is_original_not_assembly_changed':True}
(a/'evidence/exact-original-curb-mortar-profile.json').write_text(json.dumps(out,indent=2)+'\n');print(out['Near']['actual_original_same_z_mortar_ground_height_mm'],out['Far']['actual_original_same_z_mortar_ground_height_mm'])
