"""Read exact original native JSON evidence from compact text-only zlib/Base64 bundle.
No source asset body duplication; optional new isolated output only.
"""
import argparse,base64,hashlib,json,pathlib,zlib
MAX_BYTES=2_000_000
def read_bundle(path):
    bundle=json.loads(pathlib.Path(path).read_bytes())
    if bundle.get("schema")!="exact-native-json-evidence-zlib-base64-v1":raise ValueError("wrong evidence format")
    out={}
    for row in bundle["reports"]:
        name=row["name"]
        if pathlib.Path(name).name!=name or name in out or not name.endswith(".json"):raise ValueError("invalid report name")
        n=row["exact_bytes"]
        if not isinstance(n,int) or not 0<n<=MAX_BYTES:raise ValueError("report exceeds bounded expected size")
        z=base64.b64decode(row["compressed_base64"],validate=True)
        if hashlib.sha256(z).hexdigest()!=row["compressed_sha256"]:raise ValueError("compressed digest mismatch")
        dec=zlib.decompressobj()
        raw=dec.decompress(z,n+1)
        if len(raw)!=n or not dec.eof or dec.unused_data or dec.unconsumed_tail:raise ValueError("invalid exact compressed stream")
        if hashlib.sha256(raw).hexdigest()!=row["exact_sha256"]:raise ValueError("raw SHA-256 mismatch")
        if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=row["exact_git_blob"]:raise ValueError("raw Git blob mismatch")
        json.loads(raw)
        out[name]=raw
    return out
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("bundle",type=pathlib.Path);a.add_argument("--new-output",type=pathlib.Path);x=a.parse_args()
    reports=read_bundle(x.bundle)
    if x.new_output:
        x.new_output.mkdir(parents=True,exist_ok=False)
        for name,raw in reports.items():
            p=x.new_output/name
            with p.open("xb") as f:f.write(raw)
            if p.read_bytes()!=raw:raise ValueError("exact output readback mismatch")
    print(json.dumps({"verified_reports":len(reports),"exact_total_bytes":sum(map(len,reports.values()))}))
