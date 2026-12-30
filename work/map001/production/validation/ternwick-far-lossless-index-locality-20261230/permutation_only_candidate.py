"""Deterministic lossless OBJ triangle face ordering trial. No shape edits.
This is diagnostic/rejected unless exact native predeclared controls pass.
Never overwrite original canonical source path; output only to isolated workspace.
"""
import argparse
import collections
import pathlib
import hashlib

def optimize(original):
    lines=original.splitlines(keepends=True)
    faces=[l for l in lines if l.startswith(b"f ")]
    vertex_keys={}
    triangles=[tuple(vertex_keys.setdefault(x,len(vertex_keys))for x in f.split()[1:])for f in faces]
    assert triangles and all(len(x)==3 for x in triangles)
    adj=collections.defaultdict(list)
    for i,t in enumerate(triangles):
        for v in set(t):adj[v].append(i)
    remain=set(range(len(triangles)));lru=[];out=[];p=0;val={v:len(a)for v,a in adj.items()}
    while remain:
        neigh={i for v in lru for i in adj[v]if i in remain}
        rank={v:i for i,v in enumerate(lru)}
        if neigh:
            i=max(neigh,key=lambda i:(sum(v in rank for v in triangles[i]),sum(rank.get(v,-32)for v in triangles[i]),-sum(val[v]for v in triangles[i]),-i))
        else:
            while p not in remain:p+=1
            i=p
        out.append(i);remain.remove(i)
        for v in triangles[i]:
            val[v]-=1
            if v in lru:lru.remove(v)
            lru.append(v)
            if len(lru)>32:lru.pop(0)
    assert len(out)==len(faces) and len(set(out))==len(faces)
    fi=iter(faces[i]for i in out)
    result=b"".join(next(fi)if l.startswith(b"f ")else l for l in lines)
    new=result.splitlines(keepends=True)
    assert [l for l in lines if not l.startswith(b"f ")]==[l for l in new if not l.startswith(b"f ")]
    assert collections.Counter(faces)==collections.Counter(l for l in new if l.startswith(b"f "))
    assert len(result)==len(original)
    return result

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("original",type=pathlib.Path);a.add_argument("candidate",type=pathlib.Path);p=a.parse_args()
    assert not p.candidate.exists(),"never overwrite a source or prior candidate"
    b=p.original.read_bytes();c=optimize(b)
    p.candidate.write_bytes(c)
    print("permutation-only candidate bytes",len(c),hashlib.sha256(c).hexdigest())
