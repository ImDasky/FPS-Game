from pathlib import Path
import json,sys,hashlib
R=Path(__file__).resolve().parents[1]
PT=Path('production/Map001/Props/C-CABINET_WARDROBE-002')
def parts(file):
 pos=[];uv=[];normal=[];selected=None;groups={}
 for line in file.read_text().splitlines():
  tok=line.split()
  if not tok:continue
  if tok[0]=='v':pos.append(tuple(tok[1:]))
  if tok[0]=='vn':normal.append(tuple(tok[1:]))
  if tok[0]=='vt':uv.append(tuple(tok[1:]))
  if tok[:2]==['#','component']:selected=tok[2];groups[selected]=hashlib.sha256()
  if tok[0]=='f':
   for part in tok[1:]:
    a,b,c=[int(v)-1for v in part.split('/')];groups[selected].update(repr((pos[a],uv[b],normal[c])).encode()+b'\n')
 return {k:h.hexdigest()for k,h in groups.items()}
src=Path(sys.argv[1]);result={}
for t in ['Near','Far']:
 a=parts(src/PT/'meshes'/f'SM_VelinFlatFile_{t}.obj');b=parts(R/PT/'meshes'/f'SM_VelinFlatFile_{t}.obj');ident=[k for k,v in a.items()if b.get(k)==v];extra=sorted(set(b)-set(a));assert len(ident)==len(a) and extra==[f'folded_register_pan_{i}' for i in range(5)]
 result[t]={'unchanged_part_count':len(ident),'all_existing_positions_uvs_and_split_normals_identical':True,'new_parts':extra}
for a in sorted((src/PT/'textures').glob('*.png')):
 b=R/PT/'textures'/a.name;assert a.read_bytes()==b.read_bytes();result[a.name]=hashlib.sha256(b.read_bytes()).hexdigest()
(R/'proof/r1-r2-scope.json').write_text(json.dumps(result,indent=2)+'\n');print(result['Near'],result['Far'])
