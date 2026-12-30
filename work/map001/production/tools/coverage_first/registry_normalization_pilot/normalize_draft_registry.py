"""Lossless, read-only-input draft registry normalization pilot.
Outputs metadata shards to a NEW directory; never replaces expanded canonical registry.
Explicitly fail if a future input serializer/identity cannot be represented exactly.
"""
import argparse, collections, copy, hashlib, json, pathlib, re
from typing import Any

FORMAT="map001-draft-shards-v1"
LIST_PATHS={"source_paths","production_paths","preview_paths","direct_material_texture_dependencies","shared_receipt_paths_not_dependencies"}
SINGLE_PATHS={"validation_proof","independent_qa_proof","independent_refinement_proof"}
UNIFORM_FIELDS={"source_commit","actual_scope","source_provenance","final_gate_status","validation_proof"}
ID_RE=re.compile(r"^[A-Za-z0-9_-]{1,100}$")
def fail(msg):raise ValueError(msg)
def require(ok,msg):
    if not ok:fail(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def git_blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def compact(o):return json.dumps(o,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
def strict_json(b):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:fail("duplicate JSON key "+k)
            out[k]=v
        return out
    def const(x):fail("nonstandard JSON constant "+x)
    return json.loads(b,object_pairs_hook=pairs,parse_constant=const)
def render_expanded(o,style):
    s=json.dumps(o,indent=style["indent"],ensure_ascii=style["ascii"],allow_nan=False)
    return (s+style["newline"]).encode("utf-8")
def identify_style(raw,obj):
    for indent in [2,4,None,0,1,3,"\t"]:
        for ascii in [False,True]:
            for newline in ["\n",""]:
                z={"indent":indent,"ascii":ascii,"newline":newline}
                if render_expanded(obj,z)==raw:return z
    fail("unrecognized expanded JSON serialization; refuse lossy whitespace/key-order roundtrip")
def cid(prefix,b):
    # Compact stable IDs; collisions are checked by exact payload equality, never silently merged.
    return prefix+sha(b)[:16]

def bucket_id(id,bits):
    require(bits in (4,6,8),"unsupported bucket bits")
    return id[1] if bits==4 else format(int(id[1:3],16)>>(8-bits),"02x")

def make_shards(raw,bucket_bits=6):
    d=strict_json(raw);require(isinstance(d,dict)and isinstance(d.get("records"),list),"registry records")
    style=identify_style(raw,d)
    pool_paths={};pool_receipts={};raw_receipts={}
    def path_id(s):
        require(isinstance(s,str),"expected source path strings")
        k=cid("p",s.encode("utf-8"))
        require(k not in pool_paths or pool_paths[k]==s,"path identity collision")
        pool_paths[k]=s;return k
    def receipt_id(o):
        require(isinstance(o,dict)and isinstance(o.get("path"),str),"invalid receipt")
        r=cid("r",compact(o))
        require(r not in raw_receipts or compact(raw_receipts[r])==compact(o),"receipt collision")
        raw_receipts[r]=o
        pool_receipts[r]={k:path_id(v)if k=="path"else v for k,v in o.items()}
        return r
    items={};families=collections.defaultdict(list);shared_refs={}
    for rec in d["records"]:
        asset=rec.get("asset_id");require(isinstance(asset,str)and ID_RE.fullmatch(asset)and asset not in items,"invalid/duplicate asset_id")
        require(isinstance(rec.get("own_paths"),list)and isinstance(rec.get("shared_paths"),list),"receipt lists required")
        own=[receipt_id(x)for x in rec["own_paths"]]
        shared=[receipt_id(x)for x in rec["shared_paths"]]
        # Empty shared list denotes independent single asset, not an inferred shared family.
        logical={"shared":shared,"standalone":asset if not shared else None}
        family=cid("f",compact(logical))
        require(family not in shared_refs or shared_refs[family]==logical,"family digest collision")
        shared_refs[family]=logical
        families[family].append(asset);items[asset]=(rec,own,family)
    family_data={}
    for fam,assets in families.items():
        records=[items[a][0]for a in assets]
        # Source graph preserves the exact shared receipt order; common source paths are exact intersection only.
        first=records[0].get("source_paths",[])
        if all(isinstance(r.get("source_paths"),list)and all(isinstance(s,str)for s in r["source_paths"])for r in records):
            common=list(dict.fromkeys(s for s in first if all(s in r["source_paths"]for r in records)))
        else:common=[]
        if len(records)<2:common=[]
        source_ids=[path_id(x)for x in common]
        uniform={}
        for k in records[0]:
            if len(records)>1 and k in UNIFORM_FIELDS and all(k in r and compact(r[k])==compact(records[0][k])for r in records):
                v=records[0][k];uniform[k]=["p",path_id(v)]if k in SINGLE_PATHS and isinstance(v,str)else ["v",v]
        family_data[fam]={"shared_receipt_ids":shared_refs[fam]["shared"],"standalone_asset":shared_refs[fam]["standalone"],"common_source_path_ids":source_ids,"uniform_exact_fields":uniform}
    asset_shards={}
    for asset,(rec,own,fam)in items.items():
        f=family_data[fam]
        cm={p:i for i,p in enumerate(f["common_source_path_ids"])}
        fields=[]
        for k,v in rec.items():
            if k=="own_paths":fields.append([k,"r",own])
            elif k=="shared_paths":fields.append([k,"s"])
            elif k in f["uniform_exact_fields"]:fields.append([k,"f"])
            elif k in LIST_PATHS and isinstance(v,list)and all(isinstance(z,str)for z in v):
                ids=[path_id(z)for z in v]
                # Int common-source position or stable path ID, preserving original list order and duplicates.
                enc=[cm[x]if x in cm else x for x in ids]
                fields.append([k,"l",enc])
            elif k in SINGLE_PATHS and isinstance(v,str):fields.append([k,"p",path_id(v)])
            else:fields.append([k,"v",v])
        asset_shards[asset]={"family_id":fam,"ordered_fields":fields}
    # Sparse content-addressed 16-way shard buckets. Stable paths are independent of insert order.
    def buckets(pool):
        b=collections.defaultdict(dict)
        for k in sorted(pool):b[bucket_id(k,bucket_bits)][k]=pool[k]
        return dict(b)
    pp=buckets(pool_paths);rp=buckets(pool_receipts)
    header=[[k,v if k!="records"else None]for k,v in d.items()]
    manifest={"format":FORMAT,"bucket_bits":bucket_bits,"source":{"sha256":sha(raw),"git_blob":git_blob(raw),"bytes":len(raw),"serialization":style},"original_ordered_header":header,"asset_order":[r["asset_id"]for r in d["records"]],"path_buckets":sorted(pp),"receipt_buckets":sorted(rp),"family_ids":sorted(family_data),"counts":{"assets":len(items),"families":len(family_data),"unique_paths":len(pool_paths),"unique_receipts":len(pool_receipts),"expanded_receipt_occurrences":sum(len(r["own_paths"])+len(r["shared_paths"])for r in d["records"])}}
    return {"manifest":manifest,"paths":pp,"receipts":rp,"families":family_data,"assets":asset_shards}

def expand(shards):
    m=shards["manifest"];require(m["format"]==FORMAT,"unsupported shard version")
    paths={}
    for bucket,rows in shards["paths"].items():
        require(bucket in m["path_buckets"],"unexpected path bucket")
        for id,s in rows.items():
            require(isinstance(s,str)and id==cid("p",s.encode("utf-8"))and bucket_id(id,m["bucket_bits"])==bucket and id not in paths,"invalid/duplicate path id "+str(id))
            paths[id]=s
    receipts={}
    for bucket,rows in shards["receipts"].items():
        require(bucket in m["receipt_buckets"],"unexpected receipt bucket")
        for id,row in rows.items():
            require(id not in receipts and bucket_id(id,m["bucket_bits"])==bucket,"duplicate/wrong receipt bucket")
            require(row.get("path")in paths,"missing receipt path dependency "+str(id))
            o={k:paths[v]if k=="path"else v for k,v in row.items()}
            require(cid("r",compact(o))==id,"receipt body identity mismatch "+str(id))
            receipts[id]=o
    families=shards["families"]
    require(sorted(families)==sorted(m["family_ids"]),"family index mismatch")
    for id,f in families.items():
        require(id==cid("f",compact({"shared":f["shared_receipt_ids"],"standalone":f["standalone_asset"]})),"family graph identity mismatch "+str(id))
        require(all(r in receipts for r in f["shared_receipt_ids"]),"missing shared family receipt "+str(id))
        require(all(p in paths for p in f["common_source_path_ids"]),"missing family source path "+str(id))
    records=[];assets=shards["assets"]
    require(set(assets)==set(m["asset_order"])and len(m["asset_order"])==len(set(m["asset_order"])),"asset index mismatch")
    for asset in m["asset_order"]:
        x=assets[asset];require(x.get("family_id")in families,"missing asset family "+asset)
        f=families[x["family_id"]];r={}
        require(f["standalone_asset"]in(None,asset),"standalone family mismatch")
        def get_path(p):
            require(p in paths,"missing asset path "+str(p));return paths[p]
        for field in x["ordered_fields"]:
            k,mode=field[:2];require(k not in r,"duplicate field "+k)
            if mode=="r":
                require(k=="own_paths"and all(z in receipts for z in field[2]),"missing own receipt")
                v=[receipts[z]for z in field[2]]
            elif mode=="s":
                require(k=="shared_paths","invalid shared receipt reference")
                v=[receipts[z]for z in f["shared_receipt_ids"]]
            elif mode=="f":
                require(k in UNIFORM_FIELDS and k in f["uniform_exact_fields"],"missing uniform family field")
                typ,val=f["uniform_exact_fields"][k];require(typ in ("p","v"),"invalid uniform field")
                v=get_path(val)if typ=="p"else val
            elif mode=="l":
                require(k in LIST_PATHS,"unexpected list encoding")
                common=f["common_source_path_ids"]
                def resolve(z):
                    if type(z)is int:
                        require(0<=z<len(common),"invalid common source index")
                        z=common[z]
                    return get_path(z)
                v=[resolve(z)for z in field[2]]
            elif mode=="p":
                require(k in SINGLE_PATHS,"unexpected path encoding");v=get_path(field[2])
            elif mode=="v":v=field[2]
            else:fail("unknown field encoding "+mode)
            r[k]=v
        require(r.get("asset_id")==asset and isinstance(r.get("own_paths"),list)and isinstance(r.get("shared_paths"),list),"asset record identity mismatch "+asset)
        records.append(r)
    d={}
    for k,v in m["original_ordered_header"]:
        require(k not in d,"duplicate header field")
        d[k]=records if k=="records"else v
    require("records"in d,"missing records header")
    require(len(paths)==m["counts"]["unique_paths"]and len(receipts)==m["counts"]["unique_receipts"]and len(records)==m["counts"]["assets"]and len(families)==m["counts"]["families"],"normalized count mismatch")
    raw=render_expanded(d,m["source"]["serialization"])
    require(len(raw)==m["source"]["bytes"]and sha(raw)==m["source"]["sha256"]and git_blob(raw)==m["source"]["git_blob"],"expanded byte identity mismatch")
    return raw

def shard_files(shards):
    files={"manifest.json":compact(shards["manifest"])+b"\n"}
    for group in ("paths","receipts","families","assets"):
        for id,obj in shards[group].items():
            require(ID_RE.fullmatch(id),"unsafe shard filename")
            files[f"{group}/{id}.json"]=compact(obj)+b"\n"
    return files
def write_shards(shards,destination):
    require(not destination.exists(),"refuse overwrite existing shard directory");files=shard_files(shards)
    for q,b in files.items():
        p=destination/q;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    return files
def read_shards(base):
    m=strict_json((base/"manifest.json").read_bytes());out={"manifest":m}
    for key,ids in [("paths",m["path_buckets"]),("receipts",m["receipt_buckets"]),("families",m["family_ids"]),("assets",m["asset_order"])]:
        require(len(ids)==len(set(ids)),"duplicate shard file ID")
        out[key]={}
        for id in ids:
            require(isinstance(id,str)and ID_RE.fullmatch(id),"unsafe shard filename")
            out[key][id]=strict_json((base/key/(id+".json")).read_bytes())
    return out

def benchmark(old_raw,new_raw,bucket_bits=6):
    old=make_shards(old_raw,bucket_bits);new=make_shards(new_raw,bucket_bits)
    require(expand(old)==old_raw and expand(new)==new_raw,"exact roundtrip failed")
    a,b=shard_files(old),shard_files(new);update=[p for p in b if a.get(p)!=b[p]];retired=sorted(set(a)-set(b));oldcompact=len(compact(strict_json(old_raw)))+1;newcompact=len(compact(strict_json(new_raw)))+1
    def total(files):return sum(len(v)for v in files.values())
    controls=[]
    def bad(label,s):
        try:expand(s)
        except (ValueError,KeyError,IndexError,TypeError)as e:controls.append({"control":label,"rejected":True,"observed":str(e)})
        else:fail("negative did not reject "+label)
    x=copy.deepcopy(new);bucket=next(iter(x["receipts"]));r=next(iter(x["receipts"][bucket]));x["receipts"][bucket].pop(r);bad("missing exact receipt",x)
    x=copy.deepcopy(new);bucket=next(iter(x["paths"]));p=next(iter(x["paths"][bucket]));x["paths"][bucket][p]+=".not-original";bad("tampered exact path",x)
    x=copy.deepcopy(new);f=next(k for k,v in x["families"].items()if len(v["shared_receipt_ids"])>1);x["families"][f]["shared_receipt_ids"].reverse();bad("reordered shared receipt graph",x)
    x=copy.deepcopy(new);asset=x["manifest"]["asset_order"][0];field=next(y for y in x["assets"][asset]["ordered_fields"]if y[0]=="canonical_status");field[2]="SYNTHETIC_INVALID_CHANGED_STATUS";bad("planted status mutation on scratch only",x)
    # actual two history files only; logical content bytes, not Git pack compression or physical storage savings.
    report={"bucket_bits":bucket_bits,"scope":"Actual historical registry-only metadata benchmark. No production writes, source/approval changes or duplicated asset bodies; original expanded readers unchanged. Logical serialized/write payload bytes, not Git pack size, bandwidth or runtime FPS.","old":{"original_bytes":len(old_raw),"minified_expanded_bytes":oldcompact,"normalized_total_bytes":total(a),"normalized_files":len(a),"counts":old["manifest"]["counts"],"exact_roundtrip":True,"source":old["manifest"]["source"]},"new":{"original_bytes":len(new_raw),"minified_expanded_bytes":newcompact,"normalized_total_bytes":total(b),"normalized_files":len(b),"counts":new["manifest"]["counts"],"exact_roundtrip":True,"source":new["manifest"]["source"]},"actual_update":{"expanded_registry_full_write_bytes":len(new_raw),"new_or_changed_shard_write_bytes":sum(len(b[p])for p in update),"changed_or_new_shards":len(update),"unchanged_shards":sum(a.get(p)==z for p,z in b.items()),"retired_shards":retired,"changed_shard_paths":sorted(update)},"negative_controls":controls}
    return report

def draft_patch(base_raw,target_raw):
    """Make exact metadata-only append/update patch from two actual expanded snapshots.
    No deletion or implicit approval changes; target byte identity is frozen.
    """
    a,b=strict_json(base_raw),strict_json(target_raw)
    old={r["asset_id"]:r for r in a["records"]}
    order=[r["asset_id"]for r in b["records"]]
    require(len(order)==len(set(order))and set(old)<=set(order),"append/update cannot remove existing assets")
    updates=[r for r in b["records"]if r["asset_id"]not in old or compact(old[r["asset_id"]])!=compact(r)]
    return {"kind":"exact-draft-registry-append-update-v1","expected_base_sha256":sha(base_raw),"expected_target":{"sha256":sha(target_raw),"git_blob":git_blob(target_raw),"bytes":len(target_raw),"serialization":identify_style(target_raw,b)},"target_ordered_header":[[k,v if k!="records"else None]for k,v in b.items()],"target_asset_order":order,"exact_record_updates":updates}

def apply_draft_patch_to_shards(previous,patch):
    """Decode exact base, verify supplied metadata-only transition, return full target shards.
    No command implicitly writes or deletes repository paths; caller can use the file diff.
    """
    require(patch.get("kind")=="exact-draft-registry-append-update-v1","bad patch kind")
    base=expand(previous);require(sha(base)==patch["expected_base_sha256"],"stale patch base")
    old=strict_json(base);rows={r["asset_id"]:r for r in old["records"]}
    orig=set(rows);seen=set()
    for r in patch["exact_record_updates"]:
        id=r["asset_id"];require(ID_RE.fullmatch(id)and id not in seen,"duplicate/invalid patch record")
        seen.add(id);rows[id]=r
    order=patch["target_asset_order"];require(len(order)==len(set(order))and set(rows)==set(order)and orig<=set(order),"append/update asset set mismatch")
    target={}
    for k,v in patch["target_ordered_header"]:
        require(k not in target,"duplicate target header field")
        target[k]=[rows[id]for id in order]if k=="records"else v
    require("records"in target,"missing target records header")
    t=patch["expected_target"];raw=render_expanded(target,t["serialization"])
    require(len(raw)==t["bytes"]and sha(raw)==t["sha256"]and git_blob(raw)==t["git_blob"],"patch target byte identity mismatch")
    new=make_shards(raw,previous["manifest"]["bucket_bits"])
    require(expand(new)==raw,"patch rebuilt target not reversible")
    return new

def changed_file_plan(previous,new):
    """Exact bytes for changed/new logical shards, no implicit deletion."""
    a,b=shard_files(previous),shard_files(new);p=[q for q in sorted(b)if a.get(q)!=b[q]]
    return {"scope":"Logical normalized registry file update plan only, no repository operations. Keep current expanded compatibility snapshot until all readers are intentionally migrated. Commit all changed shard bodies and manifest coherently; any retired metadata shard paths listed only, not automatically deleted.","previous_expanded_sha256":previous["manifest"]["source"]["sha256"],"target_expanded_sha256":new["manifest"]["source"]["sha256"],"changed_or_new":[{"path":q,"sha256":sha(b[q]),"bytes":len(b[q])}for q in p],"retired_metadata_paths_only":sorted(set(a)-set(b)),"unchanged_count":sum(a.get(q)==z for q,z in b.items()),"logical_update_bytes":sum(len(b[q])for q in p)}

if __name__=="__main__":
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("pack");a.add_argument("expanded",type=pathlib.Path);a.add_argument("destination",type=pathlib.Path);a.add_argument("--bucket-bits",type=int,choices=(4,6,8),default=6)
    a=sub.add_parser("unpack");a.add_argument("shards",type=pathlib.Path);a.add_argument("output",type=pathlib.Path)
    a=sub.add_parser("benchmark");a.add_argument("older",type=pathlib.Path);a.add_argument("newer",type=pathlib.Path);a.add_argument("--bucket-bits",type=int,choices=(4,6,8),default=6)
    a=sub.add_parser("make-patch");a.add_argument("older",type=pathlib.Path);a.add_argument("newer",type=pathlib.Path);a.add_argument("patch",type=pathlib.Path)
    a=sub.add_parser("apply-patch");a.add_argument("previous_shards",type=pathlib.Path);a.add_argument("patch",type=pathlib.Path);a.add_argument("new_shards",type=pathlib.Path);a.add_argument("plan",type=pathlib.Path)
    a=p.parse_args()
    if a.action=="pack":
        raw=a.expanded.read_bytes();shards=make_shards(raw,a.bucket_bits);require(expand(shards)==raw,"roundtrip before writing");write_shards(shards,a.destination);require(expand(read_shards(a.destination))==raw,"disk readback roundtrip")
    elif a.action=="unpack":
        require(not a.output.exists(),"never overwrite expanded file or other existing output");b=expand(read_shards(a.shards));a.output.write_bytes(b)
    elif a.action=="make-patch":
        require(not a.patch.exists(),"never overwrite existing patch");a.patch.write_bytes(compact(draft_patch(a.older.read_bytes(),a.newer.read_bytes()))+b"\n")
    elif a.action=="apply-patch":
        require(not a.plan.exists(),"never overwrite existing plan");prior=read_shards(a.previous_shards);patch=strict_json(a.patch.read_bytes());new=apply_draft_patch_to_shards(prior,patch);write_shards(new,a.new_shards);require(expand(read_shards(a.new_shards))==expand(new),"new patch disk roundtrip");a.plan.write_text(json.dumps(changed_file_plan(prior,new),indent=2)+"\n")
    else:print(json.dumps(benchmark(a.older.read_bytes(),a.newer.read_bytes(),a.bucket_bits),indent=2))
