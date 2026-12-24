from pathlib import Path
import json,collections,hashlib,struct
r=Path(__file__).resolve().parents[1];m=r/'receiver/runtime/curb-receiving-meshes.json';out=[]
d=json.loads(m.read_text())['candidate']
for k,z in enumerate(d):
    pos={};rm=[]
    for p in z['p']:
        a=tuple(round(j*1e6) for j in p)
        if a not in pos:pos[a]=len(pos)
        rm.append(pos[a])
    edges=collections.Counter();cs=collections.Counter();par=list(range(len(pos)));gh=hashlib.sha256()
    def root(k):
        while par[k]!=k:par[k]=par[par[k]];k=par[k]
        return k
    for t in range(0,len(z['ix']),3):
        a,b,c=[rm[i] for i in z['ix'][t:t+3]]
        for i in z['ix'][t:t+3]:gh.update(struct.pack('<fff',*z['p'][i]))
        for a,b in [(a,b),(b,c),(c,a)]:
          h=tuple(sorted((a,b)));edges[h]+=1;cs[h]+=1 if a<b else -1
          aa,bb=root(a),root(b)
          if aa!=bb:par[bb]=aa
    out.append({'surface':k,'shells':len({root(i) for i in range(len(pos))}),'edges':len(edges),'edge_counts':dict(collections.Counter(edges.values())),'bad_opposing_face_pairings':sum(v!=0 for v in cs.values()),'indexed_triangle_position_sha256':gh.hexdigest()})
pas=[z['shells'] for z in out]==[4,5] and all(z['bad_opposing_face_pairings']==0 and set(z['edge_counts'])=={2} for z in out);q={'asset':'D-CURB-003','roles':out,'pass':pas,'first_diagnostic_rejected':'Six signed edge mismatches after bowing; triangulate each cap in actual deformed coordinates, not idealized pre-curve section.','scope':'Actual native reader, 1µm geometry weld; shape/collider not game-engine GPU pixel certification.'};(r/'evidence/topology.json').write_text(json.dumps(q,indent=2)+'\n');print(q);raise SystemExit(not pas)
