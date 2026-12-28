"""Reuse deterministic registered output for unchanged roles; one can regenerate the same result from full geometry.py."""
import geometry as g,json
d=json.loads((g.R/'proof/geometry.json').read_text())
for lv in ['Near','Far']:
 m=[p for p in g.made(lv=='Far') if p.role=='enamel'];n=g.output(lv,m);row=d[lv];row['parts']=[p for p in row['parts'] if p['material']!='enamel']+n['parts'];row['parts'].sort(key=lambda q:(q['material'],not('punched' in q['name']),q['name']));row['role_counts']['enamel']=n['role_counts']['enamel'];row['triangles']=sum(row['role_counts'].values());row['files'].update(n['files'])
(g.R/'proof/geometry.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print([(k,z['triangles'])for k,z in d.items()])
